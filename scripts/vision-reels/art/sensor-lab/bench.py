"""True 3D bench camera. Vertical displacement is visually magnified."""

from functools import lru_cache

import numpy as np
from camera import cad
from lesson import WORK


@lru_cache(16)
def readings(n):
    with np.load(WORK / str(n) / "data.npz") as z:
        return {k: z[k] for k in z.files}


def device(n):
    if n in (58, 65):
        return 0
    if n in (59, 60):
        return 1
    if n in (61, 66):
        return 2
    return 3


def shot(n, u, w=960, h=570, ss=2, view=0):
    d = readings(n)
    kind = device(n)
    v = 0
    profile = np.zeros(101)
    if kind == 0:
        v = np.interp(u, np.linspace(0, 1, len(d["ref"])), d["ref"]) * 1.8
    if kind == 1:
        v = -48 + u * 96
        profile = (
            np.interp(
                np.linspace(0, 1, 101), np.linspace(0, 1, len(d["ref"])), d["ref"]
            )
            * 0.225
        )
    if kind == 2:
        profile = np.interp(
            np.linspace(0, 1, 101), np.linspace(0, 1, len(d["ref"])), d["ref"]
        ) * (-2.7 if n == 66 else 2.6)
        profile *= np.cos(2 * np.pi * u) if n == 61 else u
    if kind == 3:
        v = u * np.pi * 4
    scale = [146, 146, 139, 139][kind]
    angle = [18 + u * 7, 9 + u * 8, 6 + u * 10, -27 - u * 12][kind]
    tilt = [43 - u * 12, 34 + u * 10, 16 + u * 8, 25 + 5 * u][kind]
    if view == 1:
        angle *= -0.8 if kind != 3 else 1.2
        tilt *= 0.75
    if view == 2:
        angle = 0
        tilt = 8 if kind != 3 else 21
    if kind == 3:
        scale = max(153, 94 * w / h)
    return cad(
        np.r_[kind, v, [-2, 3, -6, 7][kind], profile], w, h, angle, tilt, scale, ss=ss
    )
