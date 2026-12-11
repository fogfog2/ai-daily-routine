"""Trace a real ViT-B/16 forward pass on the cat from our Grad-CAM example."""

import argparse
import json
from pathlib import Path

import torch
from PIL import Image
from torchvision.models import ViT_B_16_Weights, vit_b_16
from torchvision.transforms.functional import normalize, to_tensor

HERE = Path(__file__).resolve().parent


@torch.inference_mode()
def measure(checkpoint):
    torch.set_num_threads(4)
    weights = ViT_B_16_Weights.IMAGENET1K_V1
    net = vit_b_16(weights=None)
    net.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
    net.eval()
    photo = Image.open(HERE.parent / "gradcam/input.png").crop((0, 0, 224, 224))
    rgb = to_tensor(photo.convert("RGB"))
    order = torch.randperm(196, generator=torch.Generator().manual_seed(270))
    patches = rgb.unfold(1, 16, 16).unfold(2, 16, 16).reshape(3, 196, 16, 16)
    shuffled = (
        patches[:, order]
        .reshape(3, 14, 14, 16, 16)
        .transpose(2, 3)
        .reshape(3, 224, 224)
    )
    prep = weights.transforms()
    inputs = normalize(torch.stack([rgb, shuffled]), prep.mean, prep.std)
    logits = net(inputs)
    tokens = net.conv_proj(inputs).flatten(2).transpose(1, 2)
    torch.testing.assert_close(tokens[0, order], tokens[1])
    hidden = torch.cat([net.class_token.expand(2, -1, -1), tokens], dim=1)
    hidden = hidden + net.encoder.pos_embedding
    maps = {}
    for index, layer in enumerate(net.encoder.layers, start=1):
        features = layer.ln_1(hidden)
        update, attention = layer.self_attention(
            features, features, features, need_weights=True
        )
        if index in (1, 6, 12):
            # CLS as query, mean over heads, omit only the CLS column for the map.
            maps[index] = attention[0, 0, 1:].tolist()
        hidden = hidden + layer.dropout(update)
        hidden = hidden + layer.mlp(layer.ln_2(hidden))
    torch.testing.assert_close(
        net.heads(net.encoder.ln(hidden)[:, 0]), logits, atol=2e-5, rtol=2e-5
    )
    scores = logits.softmax(dim=-1)
    labels = weights.meta["categories"]
    result = {
        "weights": str(weights),
        "order": order.tolist(),
        "original": {labels[i]: scores[0, i].item() for i in scores[0].topk(5).indices},
        "shuffled": {labels[i]: scores[1, i].item() for i in scores[0].topk(5).indices},
        "embedding": tokens[0, 5 * 14 + 4, :16].tolist(),
        "position": net.encoder.pos_embedding[0, 1 + 5 * 14 + 4, :16].tolist(),
        "moved_position": net.encoder.pos_embedding[
            0, 1 + order.tolist().index(74), :16
        ].tolist(),
        "example_tokens": tokens[0, [74, 80, 147, 168], :16].tolist(),
        "attention": maps,
    }
    print(result["original"], result["shuffled"])
    (HERE / "measurements.json").write_text(json.dumps(result, indent=2) + "\n", "utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    measure(parser.parse_args().checkpoint)
