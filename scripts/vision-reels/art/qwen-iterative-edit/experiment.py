"""Recompute the pixel test. Downloads only the public examples linked by Alibaba Cloud."""

import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image

BASE = "https://g-adoc.alcasset.com/media/maas_docs/sfm/en/images/"
FILES = [
    (
        "6a4b3c2d1e0f8adb.webp",
        "d769626b74319c4d9e92e3f299b3e81429567495c587b2af7adf323186f2dfdf",
    ),
    (
        "6a4b3c2d1e0f8a12.png",
        "dbe88a4e4ed36190164080166eab7c3e2c76dc312361bc081aae34ffad68c02c",
    ),
    (
        "6a4b3c2d1e0f8a11.png",
        "c9b264cce890db1f854c334795786947cc30f023e7972ef66296601855830d8b",
    ),
]
BOX = (1280, 32, 1504, 176)
POINT = (1320, 66)


def inputs(folder, fetch=False):
    out = []
    for name, expected in FILES:
        path = folder / name
        if fetch and not path.exists():
            with urlopen(BASE + name, timeout=45) as resp:
                raw = resp.read()
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError("Source changed: " + name)
            path.write_bytes(raw)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
        with Image.open(path) as im:
            assert im.mode == "RGB" and im.size == (1536, 1920)
            out.append(np.array(im))
    return out


def delta(a, b):
    return np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2).astype(np.uint8)


def outside(shape, pad):
    x0, y0, x1, y1 = BOX
    mask = np.ones(shape, bool)
    mask[max(0, y0 - pad) : y1 + pad, max(0, x0 - pad) : x1 + pad] = False
    return mask


def run(folder):
    folder.mkdir(exist_ok=True, parents=True)
    _, a, b = inputs(folder, True)
    assert not delta(a, a).any()
    d = delta(a, b)
    x, y = POINT
    xy = np.stack([a[y, x], b[y, x]]).astype(int)
    report = {
        "sample": "one pair of published PNGs",
        "point": list(POINT),
        "values": xy.tolist(),
        "absDiff": np.abs(xy[0] - xy[1]).tolist(),
        "maxDiff": int(d[y, x]),
        "box": list(BOX),
        "changedTotal": int((d > 0).sum()),
        "control": 0,
        "conditions": [],
    }
    for pad in [0, 16, 32, 64]:
        m = outside(d.shape, pad)
        hist = np.bincount(d[m].ravel(), minlength=256)
        for cutoff in [0, 5, 20]:
            hit = (d > cutoff) & m
            n = int(hit.sum())
            assert n == int(sum(hist[cutoff + 1 :]))
            report["conditions"].append(
                {"pad": pad, "threshold": cutoff, "outside": int(m.sum()), "changed": n}
            )
    mask = outside(d.shape, 0)
    yy, xx = np.where((d > 5) & mask)
    report["over5"] = [[int(x), int(y), int(d[y, x])] for y, x in zip(yy, xx)]
    report["outsideHistogram"] = np.bincount(d[mask]).tolist()
    np.savez_compressed(
        folder / "measures.npz", maxRGB=d, box=np.array(BOX), outsideMask=mask
    )
    (folder / "results.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )
    print(report)
    return report


if __name__ == "__main__":
    run(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
