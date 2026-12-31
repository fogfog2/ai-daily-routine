"""Generate a single, labelled synthetic cross section for all projections."""

from functools import lru_cache
import cv2 as cv
import numpy as np
from math import sin, cos, pi


@lru_cache(1)
def fruit():
    n = 720
    rng = np.random.default_rng(79)
    y, x = np.mgrid[-1 : 1 : complex(n), -1 : 1 : complex(n)].astype(np.float32)
    r = np.hypot(y, x)
    a = np.arctan2(y, x)
    s = a + 0.084 + 0.023 * np.sin(3 * a) + 0.009 * np.sin(7 * a + 2 * r)
    theta = (s * 10 / (2 * pi)) % 1
    v = np.minimum(theta, 1 - theta) * r
    noise = rng.normal(size=(n, n)).astype("f")
    pores = cv.GaussianBlur(noise, (7, 7), 1.25)
    rim = r + 0.004 * np.sin(8 * a) + 0.005 * pores
    inside = np.minimum.reduce([0.847 - rim, v * 1.12 - 0.0045, rim - 0.078])
    pulp = (inside > 0.0) & (
        (np.maximum(0.034 - v * 1.12, 0) ** 2 + np.maximum(rim - 0.80, 0) ** 2)
        < 0.044**2
    )
    color = np.where((rim > 0.912)[:, :, None], [255, 132, 6], [255, 231, 162]).astype(
        "f"
    )
    color[rim > 0.976] = [198, 72, 6]
    color[pulp] = [253, 117, 1]
    shine = np.zeros((n, n), np.float32)
    core = r < 0.065
    color[core] = [255, 207, 88]
    for i in range(7200):
        u = rng.uniform(-pi, pi)
        rad = rng.uniform(0.11, 0.85) ** 0.86
        cx = round((1 + rad * cos(u)) * n / 2)
        cy = round((1 + rad * sin(u)) * n / 2)
        angle = u * 180 / pi + rng.uniform(-22, 22)
        w = int(rng.integers(5, 15))
        h = int(rng.integers(2, 5))
        cv.ellipse(
            shine, (cx, cy), (w, h), angle, 0, 360, float(rng.normal(-13, 8)), -1
        )
        cv.ellipse(
            shine,
            (cx - 1, cy - 1),
            (w - 1, h - 1),
            angle,
            0,
            360,
            float(rng.normal(28, 21)),
            -1,
        )
        cv.ellipse(
            shine,
            (cx - 2, cy - 1),
            (w // 2, 1),
            angle,
            0,
            360,
            float(rng.normal(55, 30)),
            -1,
        )
    shine[~pulp] = 0
    shine += 14 * cv.GaussianBlur(noise, (3, 3), 0.9) + 25 * pores
    shine += 12 * np.sin(s * 10) * pulp + 20 * np.exp(-(((r - 0.92) / 0.022) ** 2))
    color += shine[:, :, None] * np.float32([0.43, 1, 0.9])
    color *= (1 - 0.085 * x - 0.125 * y - 0.07 * r**2)[:, :, None]
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[:, :, :3] = np.uint8(np.clip(color, 0, 255))
    rgba[:, :, 3] = np.uint8(255 * np.clip((0.992 - rim) * 200, 0, 1))
    return rgba
