"""Views of the very same inputs and binary masks used in experiment.py."""

import json
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw
from scenes import BAND, H, W, points, tomato

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("WSP_LAB_WORK", HERE.parents[4] / "video-runtime/wsp-lab"))
OUT = Path(
    os.environ.get("WSP_LAB_OUT", HERE.parents[4] / "ai-concepts/media/vision/wsp-lab")
)
OUT.mkdir(exist_ok=True, parents=True)
MEAS = json.loads((WORK / "measurements.json").read_text("utf8"))
D = json.loads((WORK / "values.json").read_text("utf8"))
DATA = {v["id"]: v for v in MEAS}


def answer(name, method):
    return next(z["answer"] for z in D[method]["rows"] if z["id"] == name)


RED = "A-5-red"
BLUE = "A-5-blue"
FULL = "A-6-none"
TOUCH = "A-6-red-overlap"


@lru_cache(60)
def view(name, mask=False):
    if mask:
        with Image.open(WORK / "masks" / (name + ".png")) as b:
            im = Image.composite(
                Image.new("RGB", (W, H), "#fe5b52"),
                Image.new("RGB", (W, H), "#0e1d2c"),
                b,
            )
        ImageDraw.Draw(im).rounded_rectangle(
            (1, 1, W - 2, H - 2), 42, None, "#456783", 4
        )
    else:
        with Image.open(WORK / "inputs" / (name + ".png")) as src:
            im = src.convert("RGB")
    return im


@lru_cache(64)
def photo(name, mask, w):
    im = view(name, mask)
    if w == W:
        return im
    return im.resize((w, round(w * H / W)), Image.Resampling.LANCZOS)


def sweep(name, k):
    if k <= 0 or k >= 1:
        return view(name, k >= 1)
    im = view(name).copy()
    h = round(H * k)
    im.paste(view(name, True).crop((0, 0, W, h)))
    ImageDraw.Draw(im).line((0, h, W, h), fill="#56e9cf", width=6)
    return im


def sliding(k):
    if k <= 0:
        return view("A-6-red")
    if k >= 1:
        return view(TOUCH)
    im = view(RED).copy()
    a, b = points(6, 0, False)[5], points(6, 0, True)[5]
    p = tuple(round(x + (y - x) * k) - 140 for x, y in zip(a, b))
    obj = tomato(5)
    im.paste(obj, p, obj)
    return im


def paste(im, layer, x, y):
    im.paste(layer, (round(x - layer.width / 2), round(y - layer.height / 2)))


def centers(name):
    return sorted(
        DATA[name]["centroids"], key=lambda p: (p[1] < BAND, round(p[1] / 240), p[0])
    )
