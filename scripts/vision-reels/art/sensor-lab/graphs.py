"""Common measurement axes in the portrait film and the print plates."""

from functools import lru_cache

import numpy as np
from bench import readings
from ink import BG, BLUE, HOT, INK, PALE, PAPER, TEAL, L, M, box, circle, line, txt
from lesson import meta
from PIL import Image, ImageDraw

PURPLE = "#844289"
PALETTE = [HOT, TEAL, PURPLE, BLUE]
POINTS = "#82939D"


def value(n, case):
    m = meta(n)
    s = readings(n)["scores"][case]
    return f"{s:.{m['precision']}f}" + m["unit"]


def clip(v):
    return min(1, max(0, v))


def path(p, xy, c, w):
    if len(xy) > 1:
        ImageDraw.Draw(p).line(xy, fill=c, width=max(1, int(w)), joint="curve")


def axes(p, x, y, w, h, limits, sz=31, shade=None):
    xl, xr, lo, hi = limits

    def xy(a, b):
        return (
            round(x + w * (a - xl) / (xr - xl)),
            round(y + h * (hi - max(lo, min(b, hi))) / (hi - lo)),
        )

    box(p, x, y, w, h, PAPER)
    if shade:
        xx = xy(shade, 0)[0]
        box(p, xx, y, x + w - xx, h, PALE)
    for i in range(5):
        v = lo + (hi - lo) * i / 4
        yy = xy(xl, v)[1]
        line(p, (x, yy), (x + w, yy), L, max(2, sz // 12))
        txt(p, x - sz * 0.58, yy, f"{v:g}", sz, M, "mono", "r")
        a = xl + (xr - xl) * i / 4
        txt(p, xy(a, 0)[0], y + h + 1.32 * sz, f"{a:g}", sz, M, "mono")
    line(p, (x, y), (x, y + h), M, 3)
    line(p, (x, y + h), (x + w, y + h), M, 3)
    return xy


def points(p, xy, c, r, edge=PAPER):
    d = ImageDraw.Draw(p)
    for a, b in xy:
        d.ellipse(
            (a - r, b - r, a + r, b + r), fill=c, outline=edge, width=max(1, r // 4)
        )


def graph(p, n, j, x, y, w, h, sz=30, u=1, mode="main"):
    d = readings(n)
    m = meta(n)
    a, b = d["x"], d["ref"]
    group = n in (62, 64)
    lim = m["bounds"]
    obs = d["obs"]
    ylabel = m["ylabel"]
    if n == 66 and j == -1:
        b = d["loads"][400]
        ylabel = "하중 (N/m)"
        lim = [0, 1000, -4, 36]
    xy = axes(p, x, y, w, h, lim, sz, {63: 2000, 65: 2}.get(n))
    txt(p, x, y - sz * 1.62, ylabel, sz, M, "b", "l")
    txt(p, x + w / 2, y + h + sz * 3, m["xlabel"], sz, M)
    lw = round(sz * 0.19)
    draw = ImageDraw.Draw(p)
    if group:
        if n == 62:
            labs = d["labels"] if j < 0 else d["y"][j]
            for k in range(4):
                ids = np.where(labs[: round(u * len(a))] == k)[0]
                points(
                    p,
                    [xy(a[i], b[i]) for i in ids],
                    PALETTE[k] if j >= 0 or mode == "truth" else M,
                    round(sz * 0.33),
                )
            if j >= 0:
                for h1, h2 in d[f"centers{j}"]:
                    cx, cy = xy(h1, h2)
                    circle(p, cx, cy, sz * 0.55, PAPER, INK, 4)
                    line(p, (cx - 10, cy), (cx + 10, cy), INK, 4)
                    line(p, (cx, cy - 10), (cx, cy + 10), INK, 4)
        else:
            if j < 0:
                ar = d["train"]
                points(
                    p,
                    [xy(*row) for row in ar[: round(u * len(ar))]],
                    M,
                    round(sz * 0.22),
                )
            else:
                for i in range(round(len(a) * u)):
                    hit = mode != "overview" and d["y"][j, i] <= 20
                    truth = d["labels"][i]
                    cx, cy = xy(a[i], b[i])
                    r = round(sz * (0.45 if hit else 0.29))
                    draw.ellipse(
                        (cx - r, cy - r, cx + r, cy + r),
                        HOT if truth else POINTS,
                        INK if hit else PAPER,
                        width=4 if hit else 1,
                    )
        return
    if n == 67:
        ci = d["radii"][max(j, 0)]
        pred = d["y"][0]

        def edge(sign):
            return [xy(xv, v + sign * ci) for xv, v in zip(a, pred)]

        if j >= 0:
            draw.polygon(edge(1) + edge(-1)[::-1], fill="#C9EBE5")
            for sign in (-1, 1):
                path(p, edge(sign), TEAL, 3)
        path(p, edge(0), INK, lw)
        if j < 0:
            points(
                p,
                [xy(*row) for row in d["train"].T[: int(u * 300)]],
                BLUE,
                round(sz * 0.22),
            )
        else:
            for i in range(round(u * len(a))):
                c = TEAL if d["covered"][j, i] else HOT
                cx, cy = xy(a[i], d["targets"][j, i])
                r = sz * 0.16
                draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
        return

    def series(vals, frac=1):
        return [xy(xv, v) for xv, v in zip(a[: 1 + round((len(a) - 1) * frac)], vals)]

    if n == 59 and j >= 0:
        z = d["y"][j]
        sd = d["sd"][j]
        draw.polygon(series(z + 2 * sd) + series(z - 2 * sd)[::-1], fill="#C4E6E5")
    if j < 0:
        path(p, series(b), INK, lw)
        if n == 66:
            points(
                p,
                [
                    xy((i + 1) * 125, v)
                    for i, v in enumerate(d["input7"][400])
                    if (i + 1) / 8 <= u
                ],
                HOT,
                round(sz * 0.43),
            )
        else:
            points(
                p,
                [xy(*row) for row in obs[: int(u * len(obs))]],
                HOT,
                round(sz * (0.38 if len(obs) < 40 else 0.22)),
            )
    else:
        color = PALETTE[j]
        if n == 59:
            points(p, [xy(*row) for row in obs], M, round(sz * 0.34))
        if n == 63 and mode == "trees":
            for tree in d["trees"][:10]:
                path(p, series(tree), L, 2)
        path(p, series(b), INK, lw)
        v = d["y"][j]
        if n == 60 and mode == "learn":
            v = d["steps"][j, min(5, int(6 * u))]
            u = 1
        pts = series(v, u)
        path(p, pts, color, lw + 2)
        for cx, cy in series(b)[:: max(2, len(b) // 43)]:
            circle(p, cx, cy, max(2, sz * 0.09), INK)
        if u < 1:
            circle(p, *pts[-1], sz * 0.4, color, PAPER, 3)


def key(n, j):
    if j == -1:
        return {
            62: "이름을 가린 운전 기록 180개",
            64: "정상 운전 기록 500개",
            66: "시험 하중 1번   /   일곱 곳에서 읽기",
            67: "파란 점은 학습 자료, 검은 선은 예측",
        }.get(n, "검은 선은 기준값, 주황 점은 입력 기록")
    return {
        59: "띠는 예측 평균에서 표준편차 두 배 범위",
        62: "같은 색은 같은 군집, 십자 표시는 중심",
        64: "주황은 변경 기록, 검은 테두리는 상위 20건",
        67: "청록은 구간 안, 주황은 구간 밖",
    }.get(n, "기준은 검은 선, 비교한 결과는 색이 있는 선")


@lru_cache(10)
def panel(n, j, u=1.0, mode="main"):
    p = Image.new("RGB", (980, 965), BG)
    m = meta(n)
    txt(
        p,
        490,
        70,
        m["names"][j] if j >= 0 else m["rig"] + "   /   가상 실험",
        47,
        PALETTE[j] if j >= 0 else INK,
    )
    graph(p, n, j, 132, 219, 790, 511, 30, u, mode)
    txt(p, 490, 916, "주황은 두 센서의 관계를 바꾼 기록" if mode == "overview" else key(n, j), 32, M, "r", "m", 935)
    return p


def score(p, n, u, show=3, extra=False):
    m = meta(n)
    d = readings(n)
    a = d["extrapolation"] if extra else d["scores"]
    txt(p, 490, 70, "학습 범위 밖 MAE" if extra else m["metric"], 43)
    top = {62: 1, 64: 20, 67: 100}.get(n, max(a) * 1.08)
    for j, (k, v) in enumerate(zip(m["names"], a)):
        y = 196 + j * 223
        txt(p, 67, y, k, 40, INK, "b", "l")
        box(p, 67, y + 69, 845, 55, L)
        if j >= show:
            txt(p, 910, y, "?", 54, M, "b", "r")
            continue
        c = PALETTE[j]
        if v > 0:
            box(p, 67, y + 69, 845 * v / top, 55, c)
        txt(p, 910, y, f"{v:.2f}W" if extra else value(n, j), 54, c, "b", "r")
    txt(
        p,
        490,
        902,
        "높을수록 일치"
        if n == 62
        else "점검 대상 20개"
        if n == 64
        else "목표 포함률 90%"
        if n == 67
        else {58: "8초 전체  ·  161시점  /  작을수록 정확",
              59: "미관측 188곳", 60: "시험 180곳", 61: "시험 80장",
              63: "2,000 rpm 초과" if extra else "학습 범위 안",
              65: "관측 종료 후의 위치", 66: "시험 하중 80개"}[n],
        33,
        M,
    )
    return p
