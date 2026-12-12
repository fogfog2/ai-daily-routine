"""Thermal experiment data and drawing functions for the film and figures."""

import json
import math
from functools import cache, lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "video-runtime/pinn"
OUT = ROOT / "ai-concepts/media/vision/physics-informed-neural-networks"
OUT.mkdir(exist_ok=True, parents=True)
BG = "#F6F6F2"
PAPER = "#FFFFFF"
INK = "#142D3C"
M = "#485F6F"
L = "#CDD7D8"
D = "#0D2636"
TEAL = "#007D78"
MINT = "#63E2D1"
HOT = "#C84C21"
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


def arrow(im, p, q, c=TEAL, w=4, head=17):
    line(im, p, q, c, w)
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    ImageDraw.Draw(im).polygon(
        [
            q,
            *[
                (q[0] - head * math.cos(a + t), q[1] - head * math.sin(a + t))
                for t in [-0.49, 0.49]
            ],
        ],
        fill=c,
    )


def flow(im, p, q, t, c=TEAL, w=4):
    arrow(im, p, q, c, w)
    circle(im, lerp(p[0], q[0], t), lerp(p[1], q[1], t), 9, c, PAPER, 2)


def stamp(im, x, y, s, c=INK, sz=29):
    w = font(sz, "mb").getlength(s) + 36
    box(im, x, y, w, sz + 25, c)
    txt(im, x + w / 2, y + (sz + 25) / 2, s, sz, PAPER, "mb")


DATA = np.load(WORK / "data.npz")
STATS = json.loads((WORK / "summary.json").read_text("utf8"))
REF = DATA["reference"]
OBS = DATA["observations"]
POINTS = DATA["checks"]
X = DATA["x"]
TIME = DATA["t"]
METHODS = [0, 80, 40]
NAMES = ["관측만", "올바른 물성", "잘못된 물성"]
PURPLE = "#743E91"
ACCENTS = [HOT, TEAL, PURPLE]
MEANS = np.array(STATS["mean_metrics"])
ERRORS = np.array([r["future_MAE_C"] for r in STATS["rows"]]).reshape(5, 3).T
GRID = {(s, a): DATA[f"pred_{s}_{a}"] for s in range(570, 575) for a in METHODS}
MODELS = [GRID[570, a] for a in METHODS]
RAMP = (
    255
    * np.power(
        np.array(
            [
                [0.01, 0.05, 0.17],
                [0.01, 0.24, 0.48],
                [0.03, 0.59, 0.53],
                [0.83, 0.76, 0.245],
                [1, 0.329, 0.035],
                [0.845, 0.074, 0.02],
                [0.37, 0.008, 0.03],
            ]
        ),
        1 / 2.2,
    )
).astype("uint8")


def temp_rgba(a):
    return np.stack(
        [np.interp(a, np.arange(20, 81, 10), v) for v in RAMP.T], -1
    ).astype("uint8")


def strip(p, x, y, w, h, data):
    m = Image.fromarray(temp_rgba(np.asarray(data)[None, :]))
    p.paste(m.resize((int(w), int(h)), Image.Resampling.BILINEAR), (int(x), int(y)))


def legend(p, x, y, w, sz=30):
    strip(p, x, y, w, sz, np.linspace(20, 80, w))
    for i in range(7):
        txt(p, x + w * i / 6, y + sz * 2.15, 20 + i * 10, sz, M, "mono")


def temperature(t, grid=REF):
    f = np.clip(t * 5, 0, 100)
    return lerp(grid[int(f)], grid[min(int(f) + 1, 100)], f % 1)


def rig(w, h, az, tilt, width, levels=0, t=0, ss=2):
    from camera import cad

    return cad(np.r_[levels, temperature(t)], w, h, az, tilt, width, ss=ss)


def path(p, pts, c, w=5):
    if len(pts) > 1:
        ImageDraw.Draw(p).line(pts, fill=c, width=w, joint="curve")


def poly(p, x, y, w, h, vals, maxval=80, col=INK, pct=1, lw=6, minval=0):
    pos = [
        (
            round(x + w * i / (len(vals) - 1)),
            round(y + h * (maxval - v) / (maxval - minval)),
        )
        for i, v in enumerate(vals)
    ]
    end = round(pct * (len(vals) - 1))
    path(p, pos[: end + 1], col, lw)
    return pos[end]


def dash(p, x, y1, y2, col=M, lw=3):
    for j in range(round(y1), round(y2), 20):
        line(p, (x, j), (x, min(y2, j + 11)), col, lw)


def axial(p, x, y, w, h, axis="time", sz=28, lo=0, hi=80, step=20):
    box(p, x, y, w, h, PAPER)
    if axis == "time":
        box(p, x + w * 0.3, y, w * 0.7, h, "#E6EFEE")
    for tick in range(lo, hi + 1, step):
        yy = y + h * (hi - tick) / (hi - lo)
        line(p, (x, yy), (x + w, yy), L, 2)
        txt(p, x - 20, yy, tick, sz, M, "mono", "r")
    for j in range(6):
        xx = x + w * j / 5
        txt(p, xx, y + h + sz * 1.35, j * (4 if axis == "time" else 20), sz, M, "mono")
    if axis == "time":
        dash(p, x + w * 0.3, y, y + h)
    line(p, (x, y), (x, y + h), M, 3)
    line(p, (x, y + h), (x + w, y + h), M, 3)


def dot(p, x, y, c, r=12):
    circle(p, x, y, r, c, PAPER, 3)


def measure(x, t, a=80):
    # Exact derivatives of the saved network for the residual panel. x in mm, t in seconds.
    s = x / 100
    z = np.array([x / 50 - 1, t / 10 - 1])
    dx = np.array([0.02, 0.0])
    dt = np.array([0.0, 0.1])
    dxx = np.zeros(2)
    for j in (0, 2, 4):
        w, b = [DATA[f"net_{a}_{j}.{k}"] for k in ("weight", "bias")]
        z = w @ z + b
        dx, dt, dxx = w @ dx, w @ dt, w @ dxx
        if j < 4:
            z = np.tanh(z)
            g = 1 - z**2
            dx, dt, dxx = g * dx, g * dt, g * (dxx - 2 * z * dx**2)
    shape = 4 * s * (1 - s)
    return np.array(
        [
            20 + 50 * shape * z[0],
            50 * shape * dt[0],
            50 * (shape * dxx[0] + 0.08 * (1 - 2 * s) * dx[0] - 0.0008 * z[0]),
        ]
    )
