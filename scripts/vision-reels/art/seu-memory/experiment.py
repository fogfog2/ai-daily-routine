"""Controlled feature retention test. NumPy and Pillow only, no model weights."""

from pathlib import Path
import json
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

N = 22
PIX = 96
SIDE = 8 * PIX
SIZES = (80, 24)
COLUMNS = (1, 6)
INK = (39, 59, 72)
GREEN = (111, 255, 92)
LIMIT = 448
RECENT = 2
HIST = LIMIT - RECENT * 64


def berry(seed):
    # Shaded tapered berry with dimpled achenes and a six-leaf calyx.
    rng = np.random.default_rng(80 + seed)
    Y, X = np.mgrid[-100:100, -100:100].astype(float)
    y = (Y - 4) / 80
    x = X / (70 * (1 - 0.32 * y))
    r = x * x + y * y
    z = np.sqrt(np.maximum(0, 1 - r))
    light = np.clip(0.83 * z - 0.32 * x - 0.39 * y, 0, 1)
    pore = np.zeros_like(x)
    gold = np.zeros_like(x)
    for j, lat in enumerate(np.linspace(-1.12, 1.21, 9)):
        for a in np.arange(-1.28 + 0.16 * (j % 2), 1.4, 0.346):
            sx = np.sin(a + rng.uniform(-0.028, 0.028)) * np.cos(lat)
            sy = np.sin(lat) + rng.uniform(-0.017, 0.017)
            q = ((x - sx) / (0.030 + 0.011 * np.cos(a))) ** 2 + ((y - sy) / 0.054) ** 2
            pore += np.exp(-q * 0.46)
            gold += np.exp(-q * 2.1)
    spec = np.exp(-((x + 0.37) ** 2 + (y + 0.35) ** 2) / 0.058)
    arr = np.stack((105 + 148 * light, 10 + 36 * light, 18 + 26 * light), -1)
    arr += (-62 * pore + 86 * spec + rng.normal(0, 4, r.shape))[..., None]
    arr += gold[..., None] * [132, 186, 98]
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255))).convert("RGBA")
    im.putalpha(Image.fromarray(np.uint8((r <= 1) * 255)))
    dr = ImageDraw.Draw(im)
    for n in range(7):
        a = 0.51 + n * 0.85 + rng.normal(0, 0.032)
        c = np.array([100.0, 45.0])
        tip = c + np.array(
            [np.cos(a) * rng.uniform(47, 74), np.sin(a) * rng.uniform(27, 42)]
        )
        mid = 0.44 * c + 0.56 * tip
        p = np.array([-np.sin(a) * 13, np.cos(a) * 10])
        dr.polygon(
            [tuple(c), tuple(mid + p), tuple(tip), tuple(mid - p)],
            fill=(52, 116 + 6 * n, 48),
        )
        dr.polygon([tuple(c), tuple(mid + p), tuple(tip)], fill=(103, 159 + 6 * n, 49))
        dr.line([tuple(c), tuple(tip)], fill=(141, 189, 81), width=2)
    dr.ellipse((91, 33, 109, 49), fill=(174, 200, 78))
    return im.rotate(float(rng.uniform(-19, 19)), resample=Image.Resampling.BICUBIC)


@lru_cache(None)
def tray():
    im = Image.new("RGB", (SIDE, SIDE), INK)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((6, 6, 761, 761), 36, outline=(104, 132, 143), width=6)
    dr.rounded_rectangle(
        (23, 101, 744, 744), 23, fill=(15, 31, 40), outline=(89, 113, 127), width=4
    )
    for j in range(3):
        for i in range(4):
            x = 119 + i * 177
            y = 213 + 207 * j
            dr.rounded_rectangle(
                (x - 83, y - 96, x + 83, y + 96),
                31,
                fill=(28, 50, 57),
                outline=(53, 75, 81),
                width=3,
            )
            fruit = berry(i + 4 * j)
            im.paste(fruit, (x - 100, y - 100), fruit)
    for k in range(12):
        x = 313 + 12 * k
        dr.rounded_rectangle((x, 37, x + 5, 65), 2, fill=(103, 139, 150))
    return im


def picture(size=0, side=0):
    im = tray().copy()
    if size:
        x = PIX * COLUMNS[side] + (PIX - size) // 2
        y = (PIX - size) // 2
        im.paste(GREEN, (x, y, x + size, y + size))
    return im


def sums(im):
    return (
        np.array(im)
        .reshape(8, PIX, 8, PIX, 3)
        .sum(axis=(1, 3), dtype=np.int64)
        .reshape(64, 3)
    )


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    blank = sums(picture())
    samples = np.stack([sums(picture(sz, side)) for sz in SIZES for side in (0, 1)])
    samples = np.concatenate((blank[None], samples))
    # The two possible sticker locations have identical baseline patches.
    assert np.array_equal(blank[1], blank[6])
    np.testing.assert_array_equal(samples[1].sum(0), samples[2].sum(0))
    metrics = []
    histories = []
    records = []
    ords = []
    scores = []
    ids = np.arange(1, N + 1)
    for m in [64, 16]:
        keep = ids[-(RECENT + HIST // m) :]
        histories.append(keep.tolist())
    for g, size in enumerate(SIZES):
        for frame in range(1, N + 1):
            seq = np.zeros((2, N), int)
            seq[:, frame - 1] = [1 + g * 2, 2 + g * 2]
            feat = samples[seq]
            prev = np.concatenate(
                (np.broadcast_to(blank, (2, 1, 64, 3)), feat[:, :-1]), axis=1
            ).sum(axis=2)
            delta = feat * 64 - prev[:, :, None, :]
            dist = (delta**2).sum(axis=3)
            order = np.argsort(-dist, axis=2, kind="stable")
            sel = order[:, :, :15]
            values = np.take_along_axis(feat, sel[:, :, :, None], axis=2) * 64
            avg = feat.sum(2, keepdims=True)
            pooled = np.concatenate((values, avg), axis=2)
            ranks = [
                int(np.where(order[i, frame - 1] == col)[0][0]) + 1
                for i, col in enumerate(COLUMNS)
            ]
            flags = []
            for m, keep in zip((64, 16), histories):
                old = np.array(keep[:-RECENT]) - 1
                compressed = pooled if m == 16 else feat * 64
                active = np.concatenate(
                    (
                        compressed[:, old].reshape(2, -1, 3),
                        feat[:, -RECENT:].reshape(2, -1, 3) * 64,
                    ),
                    axis=1,
                )
                assert active.shape == (2, LIMIT, 3)
                colors_only = np.array_equal(active[0], active[1])
                if m == 16:
                    past_ids = np.concatenate(
                        (sel[:, old], np.full((2, len(old), 1), -1)), axis=2
                    ).reshape(2, -1)
                else:
                    past_ids = np.tile(np.arange(64), (2, len(old)))
                pos = np.concatenate(
                    (past_ids, np.tile(np.arange(64), (2, RECENT))), axis=1
                )
                active = np.concatenate((active, pos[..., None]), axis=2)
                same = np.array_equal(active[0], active[1])
                flags.append(not same)
                records.append(active)
            metrics.append(
                dict(
                    px=size,
                    frame=frame,
                    ranks=ranks,
                    full=flags[0],
                    pooled=flags[1],
                    pooled_color_only=not colors_only,
                )
            )
            scores.append(dist[:, frame - 1])
            ords.append(order[:, frame - 1])
    report = dict(
        tokens=LIMIT,
        recent=RECENT,
        history=HIST,
        n=N,
        example=8,
        keep=histories,
        cases=metrics,
        top=[ords[i * N + 7][0, :15].tolist() for i in (0, 1)],
    )
    (out / "results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", "utf8"
    )
    np.savez_compressed(
        out / "measures.npz",
        pixelsums=samples,
        order=ords,
        squared=scores,
        active=np.array(records).reshape(2, N, 2, 2, LIMIT, 4),
    )
    for name, (size, side) in zip(
        ["blank", "large-L", "large-R", "small-L", "small-R"],
        [(0, 0), (80, 0), (80, 1), (24, 0), (24, 1)],
    ):
        picture(size, side).save(out / f"{name}.png")
    for size in SIZES:
        group = [q for q in metrics if q["px"] == size]
        print(group[7], {k: sum(q[k] for q in group) for k in ("full", "pooled")})
    print(histories)


if __name__ == "__main__":
    run(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
