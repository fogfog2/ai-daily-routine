"""Synthetic product shots. Analytic tomato surfaces and a thermoformed tray."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 840, 720
TAG = (699, 104)
BAND = 190
CENTERS = [(169, 318), (419, 318), (669, 318), (169, 560), (419, 560), (669, 560)]


def points(count, layout, overlap):
    order = [[0, 1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 0]][layout]
    pts = [list(CENTERS[k]) for k in order[:count]]
    if layout:
        for j, p in enumerate(pts):
            p[0] += [-4, 5, 6, -4, 4, 2][j]
            p[1] += [-3, 4, 2, -3, 3, -2][j]
    if overlap:
        a, b = (4, 5) if not layout else (0, 1)
        pts[b] = [pts[a][0] + 143, pts[a][1] + (8 if layout else -27)]
    return pts


@lru_cache(None)
def tomato(seed):
    rng = np.random.default_rng(812 + seed)
    n = 280
    yy, xx = np.mgrid[:n, :n].astype("f")
    x = (xx - 140) / rng.uniform(105, 115)
    y = (yy - 140) / rng.uniform(103, 111)
    theta = np.arctan2(y, x)
    rad = np.hypot(x, y)
    r = rad * (1 + 0.018 * np.cos(5 * theta + 0.35 * seed) + 0.015 * np.cos(3 * theta))
    z = np.sqrt(np.maximum(0, 1 - r**2))
    # Front hemisphere, soft key and a cold edge reflection.
    light = np.clip(-0.46 * x - 0.6 * y + 0.71 * z, 0, 1)
    rim = np.clip(0.82 * x - 0.42 * y - 0.08 * z, 0, 1) ** 3
    hue = rng.uniform(-6, 7)
    rgb = np.stack((93 + 157 * light**0.76, 10 + 33 * light**1.5, 12 + 18 * light), -1)
    rgb += np.stack((hue * z, 5 * z + 6 * np.cos(6 * theta) * z, -4 * z), -1)
    rgb += np.asarray([31, 18, 21]) * rim[..., None]
    rgb += np.asarray([14, 13, 9]) * (1 - z[..., None]) ** 7
    gloss = np.maximum(0, -0.35 * x - 0.48 * y + 0.804 * z)
    glint = gloss**52 + 0.32 * gloss**9
    rgb += np.float32([76, 108, 103]) * glint[..., None]
    rgb += rng.normal(0, 1.4, r.shape)[..., None]
    # Tiny beads, each lit from the same direction.
    for i in range(75):
        cx, cy = rng.uniform(-0.87, 0.87, 2)
        if cx * cx + cy * cy > 0.77:
            continue
        radius = rng.uniform(0.007, 0.036)
        ij = int(140 + 110 * cy), int(140 + 110 * cx)
        box = (slice(ij[0] - 8, ij[0] + 8), slice(ij[1] - 8, ij[1] + 8))
        dx = (xx[box] - ij[1]) / (radius * 110)
        dy = (yy[box] - ij[0]) / (radius * 110)
        h = np.hypot(dx, dy)
        rgb[box] += (
            -29 * np.exp(-(((h - 0.85) / 0.23) ** 2))
            + 137 * np.exp(-((dx + 0.31) ** 2 + (dy + 0.39) ** 2) * 12)
            + 33 * np.exp(-((dx - 0.35) ** 2 + (dy - 0.4) ** 2) * 6)
        )[..., None]
    img = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).convert("RGBA")
    img.putalpha(Image.fromarray(np.uint8(np.clip((1 - r) * 95, 0, 1) * 255)))
    u, v = 140 + rng.uniform(-45, 44), 140 + rng.uniform(-58, 16)
    phase = rng.uniform(0, 2 * pi)
    if seed % 6 != 3:
        for shadow in (True, False):
            d = ImageDraw.Draw(img)
            for j in range(6):
                a = phase + j * pi / 3 + 0.1 * cos(j * 9)
                length = 54 + 13 * sin(seed + 4.5 * j)
                c = np.array([u + 3 * shadow, v + 6 * shadow])
                t = np.array([cos(a), sin(a)]) * length
                p = np.array([-sin(a), cos(a)]) * 13
                mid = c + 0.42 * t
                tip = c + t + 0.61 * p * sin(j + seed)
                for k, color in [(1, (75, 139, 42)), (-1, (125, 173, 41))]:
                    d.polygon(
                        [tuple(c), tuple(mid + k * p), tuple(tip), tuple(mid)],
                        fill=(106, 25, 10) if shadow else color,
                    )
                if not shadow:
                    d.line(
                        [tuple(c), tuple(mid), tuple(tip)], fill=(180, 192, 66), width=2
                    )
        d.ellipse((u - 12, v - 12, u + 12, v + 12), fill=(68, 113, 28))
        d.line([(u, v), (u + 4, v - 19)], fill=(129, 154, 49), width=9)
        d.ellipse((u, v - 23, u + 8, v - 15), fill=(209, 208, 89))
    return img


def price(im, kind):
    if kind == "none":
        return
    d = ImageDraw.Draw(im)
    cx, cy = TAG
    d.ellipse(
        (cx - 76, cy - 76, cx + 76, cy + 76),
        fill="#ee303d" if kind == "red" else "#196ae0",
        outline="#fff6d9",
        width=5,
    )
    # Seven segment price numerals. Disjoint strokes do not divide the sticker.
    seg = [
        (1, 0, 17, 0),
        (18, 1, 18, 17),
        (18, 19, 18, 35),
        (1, 36, 17, 36),
        (0, 19, 0, 35),
        (0, 1, 0, 17),
        (1, 18, 17, 18),
    ]
    for j, which in enumerate(["12", "012356", "012345", "012345"]):
        x = cx - 62 + 30 * j
        y = cy - 14
        for s in which:
            x0, y0, x1, y1 = seg[int(s)]
            d.line((x + x0, y + y0, x + x1, y + y1), fill="#fffcee", width=5)
    for x in range(cx - 24, cx + 25, 12):
        d.ellipse((x - 2, cy - 35, x + 2, cy - 31), fill="#fffcee")


@lru_cache(1)
def tray():
    yy, xx = np.mgrid[:H, :W].astype("f")
    levels = np.exp(-(((xx + yy - 245) / 260) ** 2))
    b = np.uint8(np.array([9, 34, 44]) + levels[..., None] * [24, 30, 35])
    im = Image.fromarray(b)
    d = ImageDraw.Draw(im)
    for p, c, w in [
        (3, "#819da7", 4),
        (11, "#4d707e", 3),
        (22, "#173b47", 4),
        (27, "#385c68", 2),
    ]:
        d.rounded_rectangle((p, p, W - 1 - p, H - 1 - p), 44 - p, None, c, w)
    for cx, cy in CENTERS:
        for r, c in [(120, "#385465"), (117, "#0a1821"), (113, "#122a36")]:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    d.rounded_rectangle(
        (34, 31, 805, 180), 27, fill="#1e4650", outline="#5c8490", width=2
    )
    for k in range(29):
        x = 83 + 7 * k
        d.rectangle((x, 84, x + 1 + k % 3, 134), fill="#96bfc1")
    for j in range(6):
        x = 356 + j * 34
        d.ellipse((x, 98, x + 18, 116), fill="#acd2c4")
    return im


def frame(count=5, kind="red", layout=0, overlap=False):
    im = tray().copy()
    price(im, kind)
    for j, (x, y) in enumerate(points(count, layout, overlap)):
        obj = tomato(j + layout * 6)
        shadow = Image.new("L", obj.size, 0)
        shadow.paste(obj.getchannel("A").point(lambda v: int(0.5 * v)))
        im.paste(
            (0, 7, 12),
            (x - 134, y - 131, x + 146, y + 149),
            shadow.filter(ImageFilter.GaussianBlur(7)),
        )
        im.paste(obj, (x - 140, y - 140), obj)
    return im
