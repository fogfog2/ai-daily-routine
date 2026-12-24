"""Common type, colors and computed fields for video, interactive note and print."""

from pathlib import Path
from functools import lru_cache, cache
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "video-runtime/iqa"
OUT = ROOT / "ai-concepts/media/vision/quality-metrics"
OUT.mkdir(exist_ok=True, parents=True)
R = json.loads((WORK / "results.json").read_text())["rows"]
W, H = 1080, 1920
BG = "#0C161B"
CARD = "#16262D"
LINE = "#33464C"
INK = "#F6F5E9"
SILVER = "#ADC0C6"
A = "#65E3CE"
B = "#FF9261"
GOLD = "#FFDB84"
DARK = "#16242C"
TEAL = "#00786C"
RUST = "#AE3D16"
GRAY = "#4C6068"
PAPER = "#F5F5EF"
COL = [A, B]
KEY = ["A10", "B10"]


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


@cache
def font(size, style):
    f = ImageFont.truetype(
        {
            "m": "consolab.ttf",
            "e": "segoeuib.ttf",
            "r": "NotoSansKR-VF.ttf",
            "b": "NotoSansKR-VF.ttf",
            "h": "NotoSansKR-VF.ttf",
        }[style],
        size,
    )
    if style in "rbh":
        f.set_variation_by_axes([{"r": 510, "b": 710, "h": 870}[style]])
    return f


@lru_cache(450)
def glyph(s, size, col, style, width):
    while font(size, style).getlength(s) > width:
        size -= 1
    assert size >= 22, (s, size)
    f = font(size, style)
    l, t, r, b = f.getbbox(s)
    im = Image.new("RGBA", (r - l + 8, b - t + 8))
    ImageDraw.Draw(im).text((4 - l, 4 - t), s, fill=col, font=f)
    return im


def txt(im, x, y, s, size=40, col=INK, style="b", align="l", width=None):
    g = glyph(str(s), size, col, style, width or im.width - 60)
    x = round(x - {"l": 4, "c": g.width / 2, "r": g.width - 4}[align])
    y = round(y - g.height / 2)
    assert (
        x >= -5
        and x + g.width <= im.width + 5
        and y >= -4
        and y + g.height <= im.height + 4
    ), (s, x, y, im.size, g.size)
    im.paste(g, (x, y), g)


def box(im, x, y, w, h, col=LINE, r=0):
    if min(w, h) >= 1:
        ImageDraw.Draw(im).rounded_rectangle((x, y, x + w - 1, y + h - 1), r, fill=col)


def edge(im, x, y, w, h, c=INK, t=3):
    ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), outline=c, width=t)


def ln(im, points, col=LINE, width=3):
    ImageDraw.Draw(im).line(points, fill=col, width=width, joint="curve")


def dot(im, x, y, r, c):
    ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=c)


@cache
def raw(k):
    return Image.open(WORK / (k + ".png")).convert("RGB")


@cache
def field(k, attr="ssim"):
    with np.load(WORK / (k + ".npz")) as z:
        return z[attr]


def colors(arr):
    xp = [0, 0.35, 0.62, 0.83, 1]
    pal = np.array(
        [[147, 52, 17], [250, 135, 75], [61, 63, 65], [19, 143, 136], [99, 236, 207]]
    )
    return Image.fromarray(
        np.stack([np.interp(arr, xp, k) for k in pal.T], axis=-1).astype("uint8")
    )


@cache
def data(k):
    if k.startswith("ssim"):
        return colors(field(k[4:]))
    if k == "error":
        return Image.fromarray(
            (np.abs(field("shift", "diff")) * 5).clip(0, 255).astype("uint8")
        ).convert("RGB")
    return raw(k)


@lru_cache(45)
def picture(k, w, h, rect=None, hard=False):
    img = data(k)
    if rect:
        img = img.crop(rect)
    return img.resize(
        (w, h), Image.Resampling.NEAREST if hard else Image.Resampling.LANCZOS
    )


def ramp(im, x, y, w, h):
    im.paste(colors(np.linspace(0, 1, w).reshape(1, w)).resize((w, h)), (x, y))


def local(k, x, y):
    return field(k)[y - 5, x - 5]


def save_web():
    from shutil import copyfile

    for k in ["reference", "A5", "B5", "A10", "B10", "A20", "B20", "shift"]:
        copyfile(WORK / (k + ".png"), OUT / (k + ".png"))
        data("ssim" + k).save(OUT / ("ssim" + k + ".png"))


if __name__ == "__main__":
    save_web()
