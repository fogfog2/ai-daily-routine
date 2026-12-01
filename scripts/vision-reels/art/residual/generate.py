"""Render measured outputs from torchvision's ResNet-18, layer1[1], channel 0."""
import argparse
import json
from pathlib import Path

import torch
from PIL import Image
from torchvision.models import ResNet18_Weights, resnet18
from torchvision.transforms.functional import normalize, to_tensor

HERE = Path(__file__).resolve().parent


def generate(checkpoint):
    torch.set_num_threads(1)
    weights = ResNet18_Weights.IMAGENET1K_V1
    model = resnet18(weights=None if checkpoint else weights).eval()
    if checkpoint:
        model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
    photo = Image.open(HERE.parent / "gradcam" / "input.png").convert("RGB")
    pixels = normalize(to_tensor(photo), weights.transforms().mean, weights.transforms().std)
    with torch.no_grad():
        stem = model.maxpool(model.relu(model.bn1(model.conv1(pixels[None]))))
        x = model.layer1[0](stem)
        block = model.layer1[1]
        delta = block.bn2(block.conv2(block.relu(block.bn1(block.conv1(x)))))
        full = (x + delta).relu()
        torch.testing.assert_close(full, block(x))
    skip, branch, on, off = [t[0, 0] for t in (x, delta, full, delta.relu())]
    # Choose a cell where the residual attenuates a positive feature without erasing it.
    valid = (branch < -0.05) & (on > 0.05)
    row, col = divmod(int(skip.masked_fill(~valid, -torch.inf).argmax()), skip.shape[1])
    assert valid[row, col]
    limit = float(torch.stack((skip, on, off)).amax())
    for name, plane in (("skip", skip), ("on", on), ("off", off)):
        unit = (plane / limit).clamp(0, 1)
        rgb = torch.stack((18 + 219 * unit, 33 + 198 * unit, 42 + 89 * unit), dim=-1)
        Image.fromarray(rgb.round().byte().numpy()).save(HERE / (name + ".png"))
    data = dict(row=row, col=col, limit=limit, skip=float(skip[row,col]),
                residual=float(branch[row,col]), on=float(on[row,col]), off=float(off[row,col]))
    (HERE / "cell.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path)
    generate(parser.parse_args().checkpoint)
