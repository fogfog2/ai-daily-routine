"""Measured fields and reusable scientific graphics for the film and figures."""

import json
import math
from functools import cache, lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "video-runtime/weight-space"
OUT = ROOT / "ai-concepts/media/vision/weight-space-learning"
OUT.mkdir(exist_ok=True, parents=True)
INFO = json.loads((WORK / "summary.json").read_text("utf8"))
F = np.load(WORK / "weights.npz")
Z = F["z"]
BIAS = F["b"]
GEO = F["geometry"]
PERM = F["perm"]
G = GEO[481]
R = GEO[480, 5]
REC = INFO["readers"]
DATA = np.load(WORK / "reader.npz")
STEPS = [0, 10, 50, 200, 700, 1400]


def features():
    def linear(x, key):
        y = x @ DATA[key + ".weight"].T + DATA[key + ".bias"]
        return y / (1 + np.exp(-y))

    t = (Z - DATA["mu"]) / DATA["sd"]
    phi = linear(linear(t, "phi.0"), "phi.2")
    avg = phi.mean(1)
    hidden = linear(
        np.column_stack([avg, (BIAS - DATA["bmu"]) / DATA["bsd"]]), "head.0"
    )
    score = (hidden @ DATA["head.2.weight"].T + DATA["head.2.bias"]).ravel()
    assert np.allclose(1 / (1 + np.exp(-score[480:])), DATA["probs"], atol=1e-5)
    return phi, avg, hidden


PHI, AVG, HID = features()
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


def mark(im, x, y, w, h, c=TEAL):
    for j in (0, 1):
        for k in (0, 1):
            a = x + w * j
            b = y + h * k
            line(im, (a, b), (a + 32 * (1 - 2 * j), b), c, 5)
            line(im, (a, b), (a, b + 32 * (1 - 2 * k)), c, 5)


def field_at(x, y, i=481, mode="true"):
    if mode == "true":
        cx, cy, c, s, h, r = GEO[i]
        a = x - cx
        b = y - cy
        return np.hypot(np.maximum(np.abs(a * c + b * s) - h, 0), b * c - a * s) - r
    z = Z[i]
    bias = BIAS[i, 0]
    if mode == "perm":
        z = z[PERM]
    elif mode == "broken":
        z = z.copy()
        z[:, 3] = z[PERM, 3]
    elif isinstance(mode, int):
        assert i == 481
        raw = F[str(mode)]
        z = raw[:-1].reshape(24, 4)
        bias = raw[-1]
    out = bias
    for a, b, c, d in z:
        out = out + np.maximum(0, a * x / 20 + b * y / 20 + c) * d
    return out * 20


@lru_cache(40)
def field(size, mode="true", i=481, levels=True):
    v = np.linspace(-20, 20, size, dtype=np.float32)
    x, y = v[None, :], v[::-1, None]
    m = field_at(x, y, i, mode)
    scale = size / 40
    u = np.clip((m + 10) / 25, 0, 1)
    # Levels -10, -5, 0, 5, 10 and 15 mm.
    a = np.array(
        [
            [20, 60, 119],
            [55, 147, 174],
            [243, 246, 233],
            [250, 197, 131],
            [218, 99, 54],
            [135, 34, 38],
        ]
    )
    img = np.stack(
        [np.interp(u, np.linspace(0, 1, 6), a[:, j]) for j in range(3)], axis=-1
    )
    if levels:
        delta = np.abs(np.remainder(m + 1, 2) - 1)
        img *= 1 - 0.15 * np.clip(1.1 - delta * scale * 0.65, 0, 1)[..., None]
    width = max(1.3, size * 0.003)
    strength = np.clip(width + 0.5 - np.abs(m) * scale, 0, 1)[:, :, None]
    img = img * (1 - strength) + np.array(rgb(INK)) * strength
    return Image.fromarray(img.astype("uint8"))


def outline(im, x, y, size, geo=G, c=TEAL, lw=4, progress=1, dash=False):
    cx, cy, co, si, h, r = geo
    coords = []
    for angle in np.linspace(-math.pi / 2, math.pi * 1.5, 321):
        a = r * math.cos(angle) + (h if angle <= math.pi / 2 else -h)
        b = r * math.sin(angle)
        coords.append(
            (
                x + (cx + co * a - si * b) * size / 40,
                y - (cy + si * a + co * b) * size / 40,
            )
        )
    coords.append(coords[0])
    path = []
    for a, b in pairwise(coords):
        count = max(1, math.ceil(math.dist(a, b) / 3))
        for j in range(count):
            path.append(tuple(lerp(p, q, j / count) for p, q in zip(a, b)))
    path.append(coords[0])
    if int(len(path) * progress) < 2:
        return
    if dash:
        for j in range(0, int(len(path) * progress), 8):
            ImageDraw.Draw(im).line(path[j : j + 5], fill=c, width=lw)
    else:
        ImageDraw.Draw(im).line(
            path[: int(len(path) * progress)], fill=c, width=lw, joint="curve"
        )


def scale_bar(im, x, y, w, n=28):
    a = np.array(
        [
            [20, 60, 119],
            [55, 147, 174],
            [243, 246, 233],
            [250, 197, 131],
            [218, 99, 54],
            [135, 34, 38],
        ]
    )
    row = np.column_stack(
        [np.interp(np.linspace(0, 5, int(w)), np.arange(6), c) for c in a.T]
    )
    im.paste(
        Image.fromarray(row[None, :, :].astype("uint8")).resize((int(w), 26)),
        (int(x), int(y)),
    )
    for j, v in enumerate([-10, -5, 0, 5, 10, 15]):
        txt(im, x + j * w / 5, y + 58, str(v), n, M, "mono")


def weight_color(v, limit=1.32):
    a = np.asarray(rgb(BLUE if v < 0 else HOT))
    return tuple(
        np.rint(239 + (a - 239) * min(abs(float(v) / limit) ** 0.73, 1)).astype(int)
    )


def heat(im, mat, x, y, w, h, limit=1.32, gutter=1):
    n, m = mat.shape
    d = ImageDraw.Draw(im)
    for j in range(n):
        for k in range(m):
            left = round(x + w * k / m)
            top = round(y + h * j / n)
            d.rectangle(
                (
                    left,
                    top,
                    max(left, round(x + w * (k + 1) / m) - 1 - gutter),
                    max(top, round(y + h * (j + 1) / n) - 1 - gutter),
                ),
                weight_color(mat[j, k], limit),
            )


def err_legend(im, x, y, c, label, sz=27):
    circle(im, x, y, 9, c)
    txt(im, x + 21, y, label, sz, M, "r", "l")
