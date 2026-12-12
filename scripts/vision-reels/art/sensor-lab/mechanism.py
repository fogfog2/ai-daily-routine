"""A different mechanism view per episode, driven by the experiment arrays."""

import numpy as np
from bench import readings
from graphs import PALETTE, axes, path, points
from ink import (
    BG,
    BLUE,
    HOT,
    INK,
    PALE,
    PAPER,
    TEAL,
    WARM,
    D,
    L,
    M,
    arrow,
    box,
    circle,
    flow,
    line,
    txt,
)
from lesson import meta
from PIL import Image


def caption(p, s, y=68, c=INK, sz=42):
    txt(p, 490, y, s, sz, c, "b", "m", 925)


def eq(p, s, y, c=INK, sz=47):
    txt(p, 490, y, s, sz, c, "mb", "m", 922)


def blank():
    return Image.new("RGB", (980, 965), BG)


def lane(p, x, y, w, h, s, c=INK, fill=PALE, sz=38):
    box(p, x - w / 2, y - h / 2, w, h, fill)
    txt(p, x, y, s, sz, c, "b", "m", w - 22)


def chain(p, n, u, idx):
    flowlist = meta(n)["steps"].split("|")
    for j, v in enumerate(flowlist):
        y = 101 + 185 * j
        active = j == idx if idx >= 0 else j == min(int(5 * u), 4)
        lane(
            p,
            490,
            y,
            688,
            108,
            v,
            PAPER if active else INK,
            TEAL if active else PALE,
            40,
        )
        txt(p, 91, y, f"{j + 1:02d}", 33, TEAL, "mb")
        if j < 4:
            flow(p, (490, y + 62), (490, y + 121), u, M, 4)
    return p


def splitplane(p, n, k, u):
    d = readings(n)
    if n == 62:
        caption(p, ["처음 중심 세 개", "가까운 중심에 배정", "평균으로 중심 갱신"][k])
        z = np.c_[d["x"], d["ref"]]
        scale = z.std(0)
        centers = z[[5, 69, 128]]
        labels = (((z[:, None, :] - centers) / scale) ** 2).sum(-1).argmin(1)
        new = np.array([z[labels == j].mean(0) for j in range(3)])
        xy = axes(p, 119, 178, 795, 536, meta(n)["bounds"])
        for j in range(3):
            ids = np.where(labels == j)[0]
            points(p, [xy(*z[i]) for i in ids], M if k == 0 else PALETTE[j], 8)
            center = xy(*(centers[j] if k < 2 else (1 - u) * centers[j] + u * new[j]))
            circle(p, *center, 20, PALETTE[j], INK, 5)
            if k == 2:
                line(p, xy(*centers[j]), center, INK, 6)
        caption(p, "가로  회전수 (rpm)    세로  전류 (A)", 825, M, 32)
        caption(p, "표준화한 거리로 한 번 갱신하는 예시", 909, TEAL, 32)
    elif n == 64:
        xy = axes(p, 118, 173, 793, 552, meta(n)["bounds"])
        ar = d["train"][:128]
        caption(p, "임의로 경계를 긋는 과정")
        points(p, [xy(*row) for row in ar], M, 9)
        for j, seg in enumerate(
            [
                ((500, 2.31), (2100, 2.31)),
                ((1360, 2.31), (1360, 5)),
                ((1360, 3.17), (2100, 3.17)),
            ]
        ):
            if j <= k:
                a, b = [xy(*r) for r in seg]
                line(
                    p,
                    a,
                    tuple(x + (y - x) * (u if k == j else 1) for x, y in zip(a, b)),
                    PALETTE[j],
                    6,
                )
        caption(p, "가로  회전수 (rpm)    세로  전류 (A)", 830, M, 32)
        caption(p, "정상 기록 128개로 그린 분할 예시", 912, TEAL, 33)
    else:
        caption(p, "회전수 경계를 고르는 과정")
        sub = d["obs"]
        a, b = sub.T
        np.argsort(a)
        cuts = (np.sort(a)[:-1] + np.sort(a)[1:]) / 2

        def error(c):
            return sum(np.sum((v - v.mean()) ** 2) for v in [b[a <= c], b[a > c]])

        idx = int(10 + 150 * u) if k == 0 else int(np.argmin([error(v) for v in cuts]))
        cut = cuts[idx]
        xy = axes(p, 134, 186, 780, 508, [600, 2000, 40, 200])
        for j, mask in enumerate((a <= cut, a > cut)):
            points(p, [xy(*r) for r in sub[mask]], PALETTE[j], 7)
            line(
                p,
                xy(600 if not j else cut, b[mask].mean()),
                xy(cut if not j else 2000, b[mask].mean()),
                INK,
                6,
            )
        line(p, xy(cut, 40), xy(cut, 200), M, 4)
        caption(p, f"경계   {cut:.1f} rpm    /    가로선은 평균 전력", 817, TEAL, 34)
        caption(p, "전체 기록에서 첫 분할을 찾는 예시", 909, M, 33)
    return p


def mechanism(n, k, u):
    d = readings(n)
    p = blank()
    if n in (62, 63, 64):
        return splitplane(p, n, k, u)
    if n == 58:
        a, _vel, pred, gain, _ = d["fast"][60]
        z = d["obs"][60, 1]
        caption(p, "3초 순간의 위치 수정   /   mm")
        for j, (name, val, col) in enumerate(
            [("예상 위치", pred, BLUE), ("센서 기록", z, HOT), ("수정 위치", a, TEAL)]
        ):
            if j > k:
                break
            y = 197 + 206 * j
            txt(p, 88, y, name, 36, col, "b", "l")
            txt(p, 895, y, f"{val:+.3f}", 48, col, "mb", "r")
            line(p, (100, y + 76), (880, y + 76), L, 5)
            v = pred + ((z - pred) if j == 1 else a - pred if j else 0) * (
                u if j == k else 1
            )
            x = 100 + (3 + v) * 260
            circle(p, x, y + 76, 17, col, PAPER, 4)
        caption(
            p,
            [
                "위치 + 속도 × 0.05초",
                "센서 기록에서 예상 위치를 뺍니다",
                f"위치 이득 {gain:.3f}    /    차이의 약 3분의 1",
            ][k],
            863,
            M,
            36,
        )
    elif n == 59:
        caption(p, "길이 척도와 관측점의 관계")
        if k < 2:
            xy = axes(p, 128, 182, 767, 532, [0, 100, 0, 1])
            for j, l in enumerate([4, 15, 60]):
                path(
                    p,
                    [
                        xy(v, np.exp(-0.5 * (v / l) ** 2))
                        for v in np.linspace(0, 100 * u, 201)
                    ],
                    PALETTE[j],
                    7,
                )
                eqx = 199 + j * 292
                txt(p, eqx, 849, f"{l} mm", 35, PALETTE[j], "mb")
            caption(p, "가로  거리 (mm)    세로  상대적인 연결 강도", 920, M, 31)
        else:
            q = d["kernels"][1]
            for i in range(13):
                for j in range(13):
                    f = q[i, j] / 64.36
                    box(
                        p,
                        169 + 50 * j,
                        155 + 50 * i,
                        48,
                        48,
                        tuple(round(242 - f * v) for v in (234, 125, 122)),
                    )
            j = min(12, int(13 * u))
            box(p, 166, 153 + 50 * j, 654, 52, None, HOT, 4)
            caption(p, "관측점 13개 × 13개    /    길이 척도 15 mm", 897, TEAL, 34)
    elif n == 60:
        caption(p, "위치가 바뀌면 위상도 바뀝니다")
        f = [1, 2, 10][k]
        ang = 2 * np.pi * u * f
        circle(p, 485, 338, 160, PAPER, L, 5)
        xx, yy = 485 + 160 * np.cos(ang), 338 - 160 * np.sin(ang)
        line(p, (485, 338), (xx, 338), HOT, 7)
        line(p, (xx, 338), (xx, yy), TEAL, 7)
        line(p, (485, 338), (xx, yy), INK, 5)
        circle(p, xx, yy, 13, INK)
        for j, fn in enumerate((np.cos, np.sin)):
            path(
                p,
                [
                    (97 + int(v * 787), int(692 - 113 * fn(2 * np.pi * v * f)))
                    for v in np.linspace(0, u, 500)
                ],
                PALETTE[j],
                5,
            )
        caption(p, f"주황  코사인    청록  사인    /    {f}주기", 905, M, 36)
    elif n == 61:
        if k == 0:
            ar = d["noisy"][:160, [17, 32]]
            xy = axes(p, 122, 183, 782, 553, [-5, 5, -5, 5])
            points(p, [xy(*r) for r in ar], TEAL, 8)
            mu = ar.mean(0)
            v = np.linalg.svd(ar - mu, full_matrices=False)[2][0]
            line(p, xy(*(mu - 4 * u * v)), xy(*(mu + 4 * u * v)), HOT, 6)
            caption(p, "두 센서의 변위 (mm)    /    투영 예시", 862, M, 34)
            caption(p, "가장 넓게 퍼지는 방향", 928, TEAL, 33)
        else:
            caption(p, "센서 65개로 구한 주성분")
            for j in range(k):
                y = 336 + 373 * j
                line(p, (72, y), (909, y), L, 3)
                path(
                    p,
                    [
                        (81 + i * 12.8, y - v * 620)
                        for i, v in enumerate(d["axes"][j])
                        if j < k - 1 or i <= u * 64
                    ],
                    PALETTE[j],
                    6,
                )
                caption(
                    p,
                    f"{j + 1}번 축   /   전체 분산의 {d['energy'][j]:.1%}",
                    y - 160,
                    PALETTE[j],
                    35,
                )
            if k == 1:
                caption(p, "기록을 이 방향에 투영해 점수를 얻습니다", 820, M, 34)
    elif n == 65:
        caption(p, "위치와 속도로 본 움직임")
        xy = axes(p, 128, 180, 773, 545, [-12, 12, -30, 30])
        z = d["states"] * 10
        path(p, [xy(*r) for r in z[: 1 + int(300 * u)]], TEAL, 6)
        i = int(300 * u)
        pos = xy(*z[i])
        circle(p, *pos, 12, HOT)
        if i < 292:
            arrow(p, pos, xy(*z[i + 7]), HOT, 4)
        caption(p, "가로  위치 (mm)    세로  속도 (mm/s)", 830, M, 31)
        _, a, b = d["history"][-1]
        eq(p, f"a = {a:.3f} x {b:+.3f} v" if k else "x, v   →   a", 914, TEAL, 38)
    elif n == 66:
        caption(p, "입력 함수와 물어볼 위치")
        for j, text in enumerate(["하중을 읽는 쪽", "위치를 읽는 쪽"]):
            cx = 250 + 480 * j
            lane(
                p,
                cx,
                215,
                412,
                115,
                text,
                TEAL if not j else HOT,
                PALE if not j else WARM,
            )
            flow(p, (cx, 294), (cx, 390), u)
            v = d["trunk7"][int(u * 100)] if j else d["branch7"][0]
            for i, val in enumerate(v):
                c = HOT if val < 0 else TEAL
                box(p, cx - 190 + 32 * i, 533 - abs(val) * 86, 26, abs(val) * 86, c)
            arrow(p, (cx, 600), (421 + j * 136, 740), INK)
        lane(
            p,
            490,
            841,
            646,
            128,
            f"위치 {int(u * 100) * 10} mm   /   처짐 {d['y'][2, int(u * 100)]:.3f} mm",
            PAPER,
            D,
            36,
        )
    else:
        caption(p, "보정 기록의 절대 오차   /   W")
        errs = np.sort(d["errors"]) if k else d["errors"]
        xy = axes(p, 126, 187, 769, 526, [0, 200, 0, 20])
        for j, v in enumerate(errs[: int(u * 199) if k < 2 else 199]):
            line(p, xy(j + 1, 0), xy(j + 1, v), TEAL if not k or j < 180 else HOT, 3)
        if k == 2:
            v = errs[179]
            line(p, xy(0, v), xy(180, v), INK, 4)
            circle(p, *xy(180, v), 14, INK)
        caption(
            p,
            [
                "보정 기록 199개의 원래 순서",
                "작은 오차부터 큰 오차로 정렬",
                "180번째 오차  /  7.70 W",
            ][k],
            845,
            M,
            36,
        )
        caption(p, "목표 90%   ×   (199 + 1)   =   180", 915, TEAL, 34)
    return p
