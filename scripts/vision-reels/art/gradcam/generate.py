"""Recompute this episode's input and maps from CC0 photos and torchvision ResNet-18 V1."""
import argparse
import io
import json
from pathlib import Path
from urllib.request import urlopen

import torch
from PIL import Image, ImageOps
from torchvision.models import ResNet18_Weights, resnet18
from torchvision.transforms.functional import normalize, to_tensor

HERE = Path(__file__).resolve().parent
PHOTOS = "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.24.0/skimage/data/"
TARGETS = (("cat", "tabby"), ("coffee", "espresso"))


def build(source_dir, checkpoint):
    torch.set_num_threads(1)
    photo = Image.new("RGB", (448, 224))
    for i, name in enumerate(("chelsea.png", "coffee.png")):
        if source_dir:
            data = (source_dir / name).read_bytes()
        else:
            with urlopen(PHOTOS + name, timeout=30) as response:
                data = response.read()
        with Image.open(io.BytesIO(data)) as image:
            square = ImageOps.fit(image.convert("RGB"), (224, 224), Image.Resampling.LANCZOS)
            photo.paste(square, (224 * i, 0))
    photo.save(HERE / "input.png", optimize=True)

    weights = ResNet18_Weights.IMAGENET1K_V1
    model = resnet18(weights=None if checkpoint else weights).eval()
    if checkpoint:
        model.load_state_dict(torch.load(checkpoint, weights_only=True, map_location="cpu"))
    pixels = normalize(to_tensor(photo), weights.transforms().mean, weights.transforms().std)
    features = []
    hook = model.layer4.register_forward_hook(lambda module, inputs, output: features.append(output))
    logits = model(pixels.unsqueeze(0))[0]
    hook.remove()
    activation = features[0]
    _, channels, rows, cols = activation.shape
    evidence = {"width": cols, "height": rows, "channels": channels, "targets": {}}
    for key, label in TARGETS:
        index = weights.meta["categories"].index(label)
        grad = torch.autograd.grad(logits[index], activation, retain_graph=True)[0][0]
        alpha = grad.mean(dim=(1, 2))
        # After global average pooling this derivative also has an independent closed form.
        torch.testing.assert_close(alpha, model.fc.weight[index] / (rows * cols))
        contributions = alpha[:, None, None] * activation.detach()[0]
        raw = contributions.sum(dim=0).relu()
        peak = int(raw.argmax())
        r, c = divmod(peak, cols)
        strongest = int(contributions[:, r, c].argmax())
        relative = raw / raw.max()
        smooth = torch.nn.functional.interpolate(
            relative[None, None], size=(photo.height, photo.width), mode="bilinear", align_corners=False
        )[0, 0].clamp(0, 1)
        # Keep zero transparent and show positive support on a common amber-to-gold ramp.
        rgba = torch.stack((
            torch.full_like(smooth, 255), 85 + 155 * smooth,
            torch.full_like(smooth, 32), 212 * smooth
        ), dim=-1)
        Image.fromarray(rgba.round().byte().numpy()).save(HERE / f"overlay-{key}.png", optimize=True)
        plane = activation.detach()[0, strongest]
        evidence["targets"][key] = {
            "label": label, "index": index, "peak": [r, c],
            "map": relative.round(decimals=5).tolist(),
            "featureMap": (plane / plane.max()).round(decimals=5).tolist(),
            "peakChannel": strongest, "channelWeight": round(float(alpha[strongest]), 6),
            "channelActivation": round(float(activation.detach()[0, strongest, r, c]), 4),
        }
    (HERE / "maps.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="Directory with chelsea.png and coffee.png")
    parser.add_argument("--checkpoint", type=Path, help="Local resnet18-f37072fd.pth")
    args = parser.parse_args()
    build(args.source_dir, args.checkpoint)
