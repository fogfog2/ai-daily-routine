"""Projection, colors and cached type for 9:16 scenes and full-resolution plates."""

import json
import os
from functools import cache, lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
N = int(os.environ["THERMAL_EPISODE"])
TOPIC = json.loads((HERE / "topics.json").read_text("utf8"))[str(N)]
WORK = ROOT / "video-runtime/thermal-lab" / str(N)
OUT = ROOT / "ai-concepts/media/vision" / TOPIC["folder"]
OUT.mkdir(exist_ok=True, parents=True)
DATA = json.loads((WORK / "summary.json").read_text())
RAW = np.load(WORK / "data.npz")
ST = RAW["states"]
CUES = json.loads((WORK / "timeline.json").read_text("utf8"))
DURATION = CUES[-1]["until"]
FPS = 24
PROFILE = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))
BG = "#0A1424"
D = "#11233A"
L = "#29415B"
M = "#ABC0D9"
INK = "#F6F8FF"
TEAL = TOPIC["color"]
MINT = TEAL
PAPER = INK
HOT = "#FF876C"
GOLD = "#FFDF78"
COLORS = [
    "#203967",
    "#3853A1",
    "#7156BB",
    "#AD499D",
    "#E64F6F",
    "#FF7D4D",
    "#FFC555",
    "#FFED8C",
]
LUT = np.stack(
    [
        np.interp(
            np.linspace(0, 7, 256),
            np.arange(8),
            [int(c[i : i + 2], 16) for c in COLORS],
        )
        for i in (1, 3, 5)
    ],
    axis=1,
).astype("uint8")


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


def thermal(a):
    return LUT[np.clip(np.rint(255 * a), 0, 255).astype("uint8")]


def heat(im, x, y, field, size, spot=None):
    """Draw one field at a fixed range. Position is always the center."""
    data = thermal(field.reshape(9, 9))
    left, top = round(x - size / 2), round(y - size / 2)
    im.paste(
        Image.fromarray(data).resize((size, size), Image.Resampling.NEAREST),
        (left, top),
    )
    for k in range(10):
        v = round(size * k / 9)
        line(im, (left + v, top), (left + v, top + size), BG, max(1, size // 210))
        line(im, (left, top + v), (left + size, top + v), BG, max(1, size // 210))
    if spot is not None:
        r, c = divmod(int(spot), 9)
        box(
            im,
            left + c * size / 9,
            top + r * size / 9,
            size / 9,
            size / 9,
            None,
            INK,
            max(4, size // 110),
        )


def legend(im, y, w=456):
    x = im.width / 2
    im.paste(
        Image.fromarray(LUT[None]).resize((w, w // 24)),
        (int(x - w / 2), int(y - w / 48)),
    )
    txt(im, x - w / 2 - w * 0.06, y, "20°C", w * 0.074, M, "mb", "r")
    txt(im, x + w / 2 + w * 0.06, y, "40°C", w * 0.074, GOLD, "mb", "l")


def board(im, field, angle, tilt=0.65, center=(490, 422), scale=7.05, links=False):
    """Orthographic 3D assembly. World distances in mm. Draw rear rows first."""
    ca, sa = np.cos(angle), np.sin(angle)
    co, si = np.cos(tilt), np.sin(tilt)

    def p(x, y, z):
        return (
            center[0] + scale * (x * ca - y * sa),
            center[1] + scale * ((x * sa + y * ca) * si - z * co),
        )

    dr = ImageDraw.Draw(im)

    def poly(pts, c):
        dr.polygon(pts, c)

    def solid(x, y, z, w, h, t, colors, chamfer=0):
        a, b = w / 2, h / 2
        e = chamfer
        points = [
            (-a + e, -b),
            (a - e, -b),
            (a, -b + e),
            (a, b - e),
            (a - e, b),
            (-a + e, b),
            (-a, b - e),
            (-a, -b + e),
        ]
        lo = [p(x + i, y + j, z) for i, j in points]
        hi = [p(x + i, y + j, z + t) for i, j in points]
        for k in range(1, 6):
            poly([lo[k], hi[k], hi[k + 1], lo[k + 1]], colors[1 if k < 3 else 2])
        poly(hi, colors[0])

    def screw(x, y, z, r, c):
        u, v = p(x, y, z)
        dr.ellipse(
            (u - r * scale, v - r * scale * si, u + r * scale, v + r * scale * si), c
        )

    for k in range(-7, 8):
        line(im, p(-68, k * 10, -11), p(68, k * 10, -11), "#142438", 2)
        line(im, p(k * 10, -68, -11), p(k * 10, 68, -11), "#142438", 2)
    for x in [-40, 40]:
        for y in [-40, 40]:
            for h in [-10, -9, -4]:
                screw(x, y, h, 4.4, "#4A627C")
            for h in np.arange(-9, -3, 0.5):
                screw(x, y, h, 3.1, "#273951" if h % 1 else "#354B60")
    solid(0, 0, -3, 90, 90, 2.6, ("#7696AF", "#304666", "#4C6D86"), 2)
    solid(0, 0, -0.4, 90, 90, 0.4, ("#142E42", "#81A2BC", "#CAE1E8"), 2)
    for k in range(-40, 41, 10):
        for off in [-0.55, 0.55]:
            line(im, p(k + off, -40, 0), p(k + off, 40, 0), "#B98361", 2)
            line(im, p(-40, k + off, 0), p(40, k + off, 0), "#B98361", 2)
    values = thermal(field).reshape(9, 9, 3)
    for r in range(9):
        for c in range(9):
            x, y = c * 10 - 40, r * 10 - 40
            color = tuple(map(int, values[r, c]))
            solid(x, y, 0, 8.25, 8.25, 1.1, ("#93ACBD", "#223149", "#475A76"), 0.7)
            solid(x, y, 1.1, 7.65, 7.65, 0.4, (color, "#2B3C52", "#536D81"), 0.5)
            if links:
                screw(x, y, 1.6, 0.63, "#BCE9F6")
    for x, y in [(-42, -44), (42, -44), (-42, 44), (42, 44)]:
        screw(x, y, 0, 0.7, "#EEE1AF")
        screw(x, y, 0, 0.36, "#0E2033")
    return p


def bars(im, rows, y, u, mx, unit="°C", fmt=".2f", show=None):
    for j, (s, v, col) in enumerate(rows):
        yy = y + 105 * j
        txt(im, 36, yy, s, 37, INK, "b", "l", 210)
        box(im, 261, yy - 13, 482, 26, L)
        if show is not None and j >= show:
            txt(im, 947, yy, "?", 40, M, "mb", "r", 192)
            continue
        box(im, 261, yy - 13, 482 * min(v / mx, 1), 26, col)
        txt(im, 947, yy, f"{v:{fmt}}{unit}", 40, col, "mb", "r", 192)


def trace(im, data, bounds, u, rect, color=TEAL):
    x, y, w, h = rect
    lo, hi = bounds
    for z in np.linspace(0, 1, 3):
        v = y + (1 - z) * h
        line(im, (x, v), (x + w, v), L, 3)
        txt(im, x - 18, v, f"{lo + z * (hi - lo):g}", 30, M, "mb", "r")
    pts = [
        (x + w * j / (len(data) - 1), y + h * (1 - (a - lo) / (hi - lo)))
        for j, a in enumerate(data)
    ]
    index = round(u * (len(pts) - 1))
    if index:
        ImageDraw.Draw(im).line(pts[: index + 1], color, width=7, joint="curve")
    circle(im, *pts[index], 12, color, INK, 3)
    return index
