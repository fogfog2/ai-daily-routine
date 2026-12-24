"""Shared colors, typography and measurements for the film and plates."""

import json
import os
from functools import cache, lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = Path(os.environ.get("WSP_LAB_WORK", ROOT / "video-runtime/wsp-lab"))
OUT = Path(os.environ.get("WSP_LAB_OUT", ROOT / "ai-concepts/media/vision/wsp-lab"))
OUT.mkdir(exist_ok=True, parents=True)
DATA = json.loads((WORK / "values.json").read_text())
CUES = json.loads((WORK / "timeline.json").read_text("utf8"))
DURATION = CUES[-1]["until"]
FPS = 24
PROFILE = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))

BG = "#0A121D"
PAPER = "#FFFFFF"
INK = "#F3F6FB"
M = "#A4B2C6"
L = "#263B50"
D = "#0D2636"
TEAL = "#63E2D1"
MINT = "#63E2D1"
HOT = "#FF896F"
GOLD = "#FFB782"
BLUE = "#175595"
PALE = "#E0EFED"
WARM = "#F8E8DC"
COLORS = (TEAL, HOT)


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, f):
    return a + (b - a) * f


def rgb(c):
    return tuple(bytes.fromhex(c.strip("#")))


@cache
def font(size, style="b"):
    name = {
        "mono": "consola.ttf",
        "mb": "consolab.ttf",
        "en": "segoeuib.ttf",
        "serif": "georgia.ttf",
        "b": "NotoSansKR-VF.ttf",
        "r": "NotoSansKR-VF.ttf",
    }[style]
    o = ImageFont.truetype(name, int(size))
    if style in ("b", "r"):
        o.set_variation_by_axes([710 if style == "b" else 500])
    return o


@lru_cache(2500)
def glyph(st, size, color, style, width):
    while font(size, style).getlength(st) > width:
        size -= 1
    assert size >= 15, (st, size, width)
    f = font(size, style)
    l, t, r, b = f.getbbox(st)
    layer = Image.new("RGBA", (r - l + 8, b - t + 8))
    ImageDraw.Draw(layer).text((4 - l, 4 - t), st, fill=color, font=f)
    return layer


def txt(im, x, y, s, sz=34, color=INK, style="b", anchor="m", width=None):
    w = width or im.width - 38
    layer = glyph(str(s), int(sz), color, style, int(w))
    left = round(x - {"m": layer.width / 2, "l": 4, "r": layer.width - 4}[anchor])
    top = round(y - layer.height / 2)
    assert (
        left >= -4
        and left + layer.width < im.width + 5
        and top >= -4
        and top + layer.height <= im.height + 4
    ), (s, left, top, im.size)
    im.paste(layer, (left, top), layer)


def middle(im, other, x, y):
    im.paste(other, (round(x - other.width / 2), round(y - other.height / 2)))


def line(im, a, b, c=L, w=3):
    ImageDraw.Draw(im).line(
        [tuple(map(round, a)), tuple(map(round, b))], fill=c, width=w
    )


def circle(im, x, y, r, c, stroke=None, lw=3):
    ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), c, stroke, width=lw)


def box(im, x, y, w, h, c, stroke=None, lw=2):
    ImageDraw.Draw(im).rectangle(
        (round(x), round(y), round(x + w), round(y + h)),
        fill=c,
        outline=stroke,
        width=lw,
    )
