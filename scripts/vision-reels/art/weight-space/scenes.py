"""Original animation drawn directly from the two learning stages."""

import math
from functools import lru_cache

import numpy as np
from base import (
    AVG,
    BG,
    BIAS,
    BLUE,
    GEO,
    HID,
    HOT,
    INK,
    PALE,
    PAPER,
    PERM,
    PHI,
    REC,
    TEAL,
    WARM,
    D,
    G,
    L,
    M,
    R,
    Z,
    arrow,
    box,
    circle,
    ease,
    err_legend,
    field,
    flow,
    heat,
    lerp,
    line,
    mark,
    middle,
    outline,
    scale_bar,
    stamp,
    txt,
)
from PIL import Image


def plate(i, w, h, az, tilt, width, ss=2):
    from camera import cad

    return cad(GEO[i], w, h, az, tilt, width, ss=ss)


@lru_cache(12)
def still(i, w, h, az=0, tilt=0, width=92):
    return plate(i, w, h, az, tilt, width, 3)


def path_for(geom, a, rho):
    x, y, c, s, h, _ = geom
    sign = 1 if math.cos(a) > 0 else -1
    q = rho * math.cos(a) + sign * h
    v = rho * math.sin(a)
    return x + c * q - s * v, y + s * q + c * v


def pair(p, u, mode=0):
    for j in range(2):
        x = 242 + j * 496
        geo = GEO[480 + j]
        color = [TEAL, HOT][j]
        if mode == 0:
            im = plate(480 + j, 476, 432, 12 + u * 22, 44 - 12 * u, 101)
        else:
            im = still(480 + j, 476, 432, 0, 0, 86)
        middle(p, im, x, 320)
        stamp(p, x - 226, 118, "A" if not j else "B", color)
        txt(p, x, 62, ["원형 구멍", "긴 구멍"][j], 38, color)
        if mode:
            outline(p, x, 320, 476 * 40 / 86, geo, color, 5)
        if mode == 2:
            # First conceal the drawing. Only the parameters remain as input.
            h = round(432 * ease(u * 2.3))
            if h:
                box(p, x - 238, 104, 476, h, PALE if not j else WARM)
                if h > 324:
                    txt(p, x, 320, "?", 121, color, "en")
        if mode == 1:
            outline(p, x, 703, 402, geo, color, 5, progress=ease(2 * u))
            txt(p, x, 887, f"{math.pi * R**2:.1f} mm²", 35, INK, "mb")
        elif mode == 2:
            heat(p, Z[480 + j].T, x - 218, 630, 436, 160)
            txt(p, x, 872, f"CHECKPOINT  {480 + j}", 29, M, "mb")
        elif mode == 3:
            heat(p, Z[480 + j].T, x - 218, 580, 436, 136)
            flow(p, (x, 740), (x, 810), u, color)
            txt(p, x, 874, ["원형 판정", "긴 구멍 판정"][j], 38, color)
        else:
            outline(p, x, 716, 396, geo, color, 6, ease(u * 2))
            diam = 2 * (geo[4] + geo[5])
            txt(p, x, 898, f"{diam:.2f} × {2 * geo[5]:.2f} mm", 27, M, "mb")


def cloud3d(p, u):
    # The first three coordinates are genuine (wx, wy, bias) values, not an embedding.
    a = 0.3 + 1.6 * u
    co = math.cos(a)
    si = math.sin(a)

    def project(x, y, z):
        return (
            round(498 + 178 * (x * co + y * si)),
            round(504 + 85 * (x * si - y * co) - 205 * z),
        )

    for j in np.linspace(-1.5, 1.5, 7):
        line(p, project(j, -1.5, -0.86), project(j, 1.5, -0.86), L, 2)
        line(p, project(-1.5, j, -0.86), project(1.5, j, -0.86), L, 2)
    for v, key in zip([(1.65, 0, 0), (0, 1.65, 0), (0, 0, 1.35)], ["wx", "wy", "b"]):
        pos = project(*v)
        arrow(p, project(0, 0, 0), pos, M, 3)
        txt(p, pos[0], pos[1] - 32, key, 30, INK, "mb")
    a = Z[480:, 0, :3]
    for i, (x, y, z) in enumerate(a):
        pos = project(x, y, z)
        if not (44 < pos[0] < 940 and 123 < pos[1] < 838):
            continue
        circle(p, *pos, 8, [TEAL, HOT][i % 2], PAPER, 2)
    here = project(*a[1])
    line(p, here, project(*a[1, :2], -0.86), HOT, 3)
    circle(p, *here, 17, HOT, PAPER, 4)
    txt(p, 490, 62, "한 뉴런의 매개변수 세 개로 본 시험 모델 120개", 35)
    err_legend(p, 263, 905, TEAL, "원형", 30)
    err_legend(p, 579, 905, HOT, "긴 구멍", 30)


def overview(p, k, u):
    if k in (1, 3):
        cloud3d(p, u)
        return
    middle(p, still(481, 797, 444, 13, 50, 108), 490, 233)
    flow(p, (490, 478), (490, 567), u)
    heat(p, Z[481].T, 84, 600, 822, 213)
    for j, t in enumerate(["wx", "wy", "b", "v"]):
        txt(p, 46, 625 + 53 * j, t, 27, M, "mb")
    j = min(23, int(u * 24))
    mark(p, 84 + 34.25 * j, 600, 34.25, 211, INK)
    txt(
        p,
        490,
        894,
        "24 × 4  +  1   =   97" if k == 2 else "입력 가중치 · 편향 · 출력 가중치",
        39,
        INK,
        "mb" if k == 2 else "b",
    )


def distance(p, k, u):
    if k == 0:
        r = ease(u * 1.3)
        im = plate(481, 967, 814, 25 * (1 - r), 49 * (1 - r), 101 - 42 * u)
        middle(p, im, 490, 432)
        if r > 0.99:
            mark(
                p,
                490 - 967 * 20 / (101 - 42 * u),
                432 - 967 * 20 / (101 - 42 * u),
                967 * 40 / (101 - 42 * u),
                967 * 40 / (101 - 42 * u),
            )
        txt(p, 490, 909, "중앙 40 × 40 mm  ·  모서리 체결 구멍 제외", 31, M)
        return
    size = 706
    x = 490
    y = 386
    if k < 3:
        im = still(481, size, size, 0, 0, 40)
        middle(p, im, x, y)
        outline(p, x, y, size, G, TEAL, 5)
        angle = 0.52
        bx, by = path_for(G, angle, G[5])
        sign = (6.15 - 3 * u) if k == 1 else (-4 * math.cos(2 * math.pi * 0.75 * u))
        # For the outside sample move from 4.7 to 3.1 mm so x stays in view.
        if k == 1:
            sign = 4.7 - 1.6 * u
        px, py = path_for(G, angle, G[5] + sign)

        def xy(a, b):
            return (x + a * size / 40, y - b * size / 40)

        q = xy(px, py)
        ref = xy(bx, by)
        line(p, (137, q[1]), (843, q[1]), PAPER, 2)
        line(p, (q[0], 33), (q[0], 739), PAPER, 2)
        line(p, q, ref, HOT, 7)
        circle(p, *ref, 9, TEAL, PAPER)
        circle(p, *q, 13, HOT, PAPER)
        pcol = BLUE if sign < -0.01 else HOT if sign > 0.01 else TEAL
        txt(
            p,
            490,
            814,
            f"d = {0.0 if abs(sign) < 0.005 else sign:+.2f} mm",
            57,
            pcol,
            "mb",
        )
        txt(
            p,
            490,
            907,
            "경계까지의 최단 거리"
            if k == 1
            else "안쪽은 음수     경계는 0     바깥은 양수",
            32,
            M,
        )
    else:
        middle(p, field(size), x, y)
        row = round(640 * u) + 55
        line(p, (137, row), (842, row), PAPER, 4)
        circle(p, 491, row, 11, INK, PAPER)
        scale_bar(p, 185, 801, 610, 29)
        txt(p, 490, 929, "부호 있는 거리  /  mm", 31, M)


def fit(p, k, u):
    arr = [(0,), (10, 50), (50, 200, 700, 1400), (1400,)][k]
    step = arr[min(int(len(arr) * u), len(arr) - 1)]
    middle(p, field(700, step), 490, 385)
    outline(p, 490, 385, 700, G, PAPER, 5, 1, True)
    stamp(p, 162, 60, f"STEP  {step:04d}", D, 28)
    if k in [0, 3]:
        px, py = path_for(G, -1 + u * 2, G[5])
        circle(p, 490 + px * 17.5, 385 - py * 17.5, 10, INK, PAPER)
    if k == 1:
        row = round(620 * u) + 65
        line(p, (142, row), (839, row), INK, 3)
    color = HOT if k < 2 else TEAL
    ticks = [0, 10, 50, 200, 700, 1400]
    line(p, (145, 815), (835, 815), L, 3)
    for j, v in enumerate(ticks):
        x = 145 + 138 * j
        circle(p, x, 815, 13 if v == step else 6, color if v <= step else M)
        txt(p, x, 862, str(v), 27, color if v == step else M, "mb")
    txt(p, 490, 929, "흰 점선  설계 경계     /     검은 선  예측 거리 0", 30, INK, "r")


def dataset(p, k, u):
    if k < 2:
        for j in range(4):
            for m in range(4):
                i = 480 + j * 4 + m
                x = 132 + 239 * m
                y = 131 + 201 * j
                color = TEAL if i % 2 == 0 else HOT
                if k == 0:
                    box(p, x - 108, y - 87, 218, 178, PAPER)
                    outline(p, x, y, 214, GEO[i], color, 4)
                else:
                    heat(p, Z[i].reshape(8, 12), x - 105, y - 73, 210, 146)
                if j * 4 + m == min(15, int(u * 16)):
                    mark(p, x - 108, y - 87, 218, 178, color)
        txt(
            p,
            490,
            900,
            "시험 쌍 중 8쌍의 설계 윤곽"
            if not k
            else "각 모델의 매개변수 96개  ·  출력 편향 생략",
            32,
            M,
        )
    else:
        for j in range(2):
            y = 223 + j * 481
            color = [TEAL, HOT][j]
            heat(p, Z[480 + j].T, 48, y - 109, 430, 199)
            txt(p, 260, y + 161, f"모델 {480 + j}", 34, M)
            flow(p, (498, y), (623, y), u, color)
            box(p, 647, y - 91, 275, 181, PALE if j == 0 else WARM)
            txt(p, 785, y, ["원형", "긴 구멍"][j], 48, color)
        txt(p, 490, 467, "두 번째 신경망이 읽는 입력", 32, M)


def network(p, k, u):
    if k < 2:
        for j in range(24):
            x = 111 + j * 33
            y = 474
            sel = 0 if k else min(23, int(24 * u))
            if j != sel:
                for start in [(297, 166), (683, 166), (490, 795)]:
                    line(p, start, (x, y), L, 2)
                circle(p, x, y, 10, M)
        x = 111 + sel * 33
        for j, start in enumerate([(297, 166), (683, 166)]):
            flow(p, start, (x, 474), u, TEAL, 6)
            circle(p, *start, 43, INK)
            txt(p, *start, "xy"[j], 43, PAPER, "mb")
        flow(p, (x, 474), (490, 795), u, HOT, 6)
        circle(p, 490, 795, 49, INK)
        txt(p, 490, 795, "d", 44, PAPER, "mb")
        circle(p, x, 474, 17, HOT, PAPER)
        txt(p, 490, 54, "입력 좌표", 36)
        txt(p, 490, 570, "은닉 뉴런 24개", 30, M)
        txt(
            p,
            490,
            916,
            "예측한 거리" if not k else "뉴런 1    (-0.446, -0.196, +0.039, -0.081)",
            30,
            INK,
        )
    else:
        bad = k == 3
        t = ease(u * 2)
        txt(p, 250, 76, "위  원래 배열", 34)
        txt(
            p,
            730,
            76,
            "아래  출력만 교환" if bad else "아래  묶음 이동",
            34,
            HOT if bad else TEAL,
        )
        for j in range(24):
            for c in range(4):
                x = 80 + j * 34
                z = Z[481, j, c]
                new = np.where(PERM == j)[0][0] if not bad or c == 3 else j
                x2 = 80 + lerp(j, new, t) * 34
                from base import weight_color

                box(p, x, 134 + 32 * c, 31, 30, weight_color(z))
                box(p, x2, 360 + 32 * c, 31, 30, weight_color(z))
            if j % 2 == 1:
                line(p, (x + 13, 270), (x2 + 13, 353), HOT if bad else TEAL, 2)
        middle(p, field(358, "fit"), 249, 700)
        middle(
            p,
            field(358, ("broken" if bad else "perm") if t > 0.55 else "fit"),
            731,
            700,
        )
        txt(
            p,
            490,
            927,
            "평균 절대 변화 6.13 mm" if bad else "최대 절대 변화 0.000006 mm 미만",
            31,
            HOT if bad else TEAL,
        )


def reader(p, k, u):
    if k == 0:
        txt(p, 490, 77, "배열 순서를 그대로 사용하는 방식", 38)
        heat(p, Z[481].T, 71, 182, 840, 244)
        selected = min(23, int(24 * u))
        box(p, 72 + selected * 35, 173, 33, 263, None, INK, 4)
        flow(p, (490, 468), (490, 597), u, HOT)
        z = np.r_[Z[481].flatten(), BIAS[481]]
        heat(p, z[None, :], 54, 667, 873, 84)
        box(p, 54 + selected * 36, 657, 35, 104, None, INK, 4)
        txt(p, 490, 874, "한 줄에 97개  ·  입력 위치마다 다른 가중치", 33, M)
        return
    idx = min(23, int(24 * u))
    heat(p, Z[481], 92, 102, 190, 602)
    box(p, 90, 101 + idx * 25.08, 194, 26, None, INK, 4)
    txt(p, 187, 48, "뉴런별 4개", 31, M)
    for j in range(0, 24, 2):
        line(p, (293, 115 + j * 25), (470, 115 + j * 25), L, 2)
    flow(p, (294, 115 + idx * 25), (464, 115 + idx * 25), u)
    heat(p, PHI[481], 476, 102, 440, 602, 4, 0)
    txt(p, 695, 48, "공유 변환  ·  특징 64개", 31, M)
    box(p, 475, 101 + idx * 25.08, 442, 26, None, INK, 4)
    if k == 1:
        j = Z[481, idx]
        txt(p, 490, 796, f"뉴런 {idx + 1:02d}", 32, TEAL)
        txt(p, 490, 879, "   ".join(f"{v:+.3f}" for v in j), 39, INK, "mb")
    else:
        txt(p, 220, 815, "특징별 평균", 34, TEAL)
        for j in range(4):
            arrow(p, (530 + j * 110, 723), (530 + j * 110, 765), TEAL)
        heat(p, AVG[481:482], 476, 783, 440, 66, 2.4, 0)
        if k == 3:
            txt(p, 490, 912, "평균 벡터 64개 성분 + 편향 1개  →  긴 구멍", 32, HOT)
        else:
            txt(p, 490, 912, "24개 행의 순서가 바뀌어도 평균은 동일", 30, M)


def dot_plot(p, u, show=True):
    x = 137
    top = 201
    bot = 752
    txt(p, 73, 80, "분류 정답률  /  %", 32, M, "b", "l")
    for v in range(50, 101, 10):
        y = bot - (v - 50) * (bot - top) / 50
        line(p, (x, y), (935, y), L, 2)
        txt(p, x - 27, y, v, 28, M, "mono", "r")
    for j in range(2):
        x = 335 + j * 396
        col = [HOT, TEAL][j]
        vals = [r["correct"] / 1.2 for r in REC[j * 5 : j * 5 + 5]]
        avg = np.mean(vals)
        yy = bot - (avg - 50) * (bot - top) / 50
        for m, v in enumerate(vals):
            y = bot - (v - 50) * (bot - top) / 50
            h = ease((u - 0.10 * m) * 2) if not show else 1
            if h > 0:
                circle(p, x + (m - 2) * 38, y, 13 * h, col, PAPER, 2)
        line(p, (x - 107, yy), (x + 107, yy), col, 4)
        txt(p, x, 830, ["순서대로 펼침", "뉴런별 묶음"][j], 36, col)
        if show or u > 0.8:
            txt(p, x, yy - 93, f"{avg:.1f}%", 60, col, "en")
    txt(p, 490, 926, "점 5개는 초기값별 결과  ·  가로선은 평균", 30, M, "r")


def test(p, k, u):
    if not k:
        txt(p, 490, 68, "모델 600개를 쌍 단위로 분리", 37)
        for v in range(600):
            c = TEAL if v < 400 else BLUE if v < 480 else HOT
            x = 130 + 40 * (v % 20)
            y = 159 + 18 * (v // 20)
            if v < 600 * u:
                box(p, x, y, 32, 12, c)
            else:
                box(p, x, y, 32, 12, L)
        for j, (nm, count, col) in enumerate(
            [("학습", 400, TEAL), ("검증", 80, BLUE), ("시험", 120, HOT)]
        ):
            x = 201 + j * 289
            txt(p, x, 794, count, 61, col, "en")
            txt(p, x, 886, nm, 33)
    elif k < 3:
        dot_plot(p, u, k == 2)
    else:
        pair(p, u, 3)


def stress(p, k, u):
    if k == 0:
        txt(p, 490, 61, "한 모델에서 순서를 20번 교체", 35)
        order = torch_perms()
        for j in range(20):
            x = 51 + 222 * (j % 4)
            y = 135 + 146 * (j // 4)
            heat(p, Z[481, order[j]].T, x, y, 204, 106)
            if j == min(19, int(u * 20)):
                mark(p, x, y, 204, 106, INK)
        txt(p, 490, 910, "120개 모델 × 20회 × 분류기 초기값 5개", 32, M)
    elif k < 3:
        for j in range(2):
            y = 122 + j * 423
            col = [HOT, TEAL][j]
            txt(p, 62, y, ["순서대로 펼침", "뉴런별 묶음"][j], 39, INK, "b", "l")
            n = sum(r["flips"] for r in REC[5 * j : 5 * j + 5])
            txt(
                p,
                921,
                y,
                f"{n / 12000:.1%}" if not (j == 1 and k == 1) else "?",
                58,
                col,
                "en",
                "r",
            )
            percent = 100 * n / 12000
            for v in range(100):
                x = 71 + 42 * (v % 20)
                yy = y + 80 + v // 20 * 38
                box(p, x, yy, 33, 28, L)
                amount = min(1, max(0, percent * (u if k == j + 1 else 1) - v))
                if amount > 0:
                    box(p, x, yy, 33 * amount, 28, col)
            if k > j:
                txt(p, 490, y + 324, f"판정 변경   {n:,} / 12,000회", 34, col)
    else:
        txt(p, 490, 68, "순서에는 강해도 틀릴 수 있습니다", 38)
        for j, i in enumerate([481, 483]):
            x = 244 + 492 * j
            middle(p, field(417, "fit", i), x, 365)
            outline(p, x, 365, 417, GEO[i], PAPER, 4, 1, True)
            txt(p, x, 660, f"실제  긴 구멍  ·  {i}", 30, M)
            txt(p, x, 756, ["예측  긴 구멍", "예측  원형"][j], 39, [TEAL, HOT][j])
        txt(p, 490, 898, "묶음 분류기  ·  초기값 270에서의 두 사례", 30, M, "r")


@lru_cache(1)
def torch_perms():
    import torch

    g = torch.Generator().manual_seed(812)
    return torch.stack(
        [torch.rand(120, 24, generator=g).argsort(1)[1] for _ in range(20)]
    ).numpy()


def research(p, k, u):
    if k == 0:
        heat(p, Z[481].T, 81, 123, 818, 176)
        heat(p, Z[481, PERM].T, 81, 384, 818, 176)
        for j in range(0, 24, 3):
            line(
                p,
                (98 + j * 34, 305),
                (98 + int(np.where(PERM == j)[0][0]) * 34, 375),
                TEAL,
                3,
            )
        flow(p, (490, 606), (490, 717), u)
        heat(p, AVG[481:482], 81, 768, 818, 84, 2.4)
        txt(p, 490, 919, "같은 특징 벡터", 34, M)
    elif k == 1:
        # Real cosine neighbours in the learned hidden representation.
        scores = (
            HID[:400]
            @ HID[481]
            / np.maximum(
                1e-7, np.linalg.norm(HID[:400], axis=1) * np.linalg.norm(HID[481])
            )
        )
        order = scores.argsort()[::-1][:3]
        middle(p, field(383, "fit"), 490, 235)
        for j, i in enumerate(order):
            x = 184 + j * 306
            flow(p, (490, 448), (x, 558), u)
            middle(p, field(250, "fit", int(i)), x, 707)
            txt(p, x, 893, f"{i}  /  {scores[i]:.3f}", 26, M, "mb")
    elif k == 2:
        txt(p, 490, 83, "가중치 생성  ·  개념도", 37)
        txt(p, 490, 216, "원하는 형상이나 조건", 36, TEAL)
        flow(p, (490, 273), (490, 391), u)
        box(p, 176, 414, 628, 118, INK)
        txt(p, 490, 473, "가중치 생성 모델", 40, PAPER)
        flow(p, (490, 565), (490, 682), u)
        for j in range(24):
            x = 95 + 33 * j
            for m in range(4):
                box(p, x, 712 + m * 32, 27, 27, TEAL if j / 24 <= u else L)
        txt(p, 490, 917, "새 신경망에 쓸 가중치", 34, M)
    elif k == 3:
        dataset(p, 0, u)
    elif k == 4:
        pair(p, u, 3)
    else:
        middle(p, plate(481, 964, 761, 33 - 20 * u, 43 - 11 * u, 100), 490, 425)
        heat(p, Z[481].T, 91, 844, 798, 102)


def scene(s, k, u):
    p = Image.new("RGB", (980, 970), BG)
    if s == 0:
        if k == 0:
            pair(p, u, 0)
        elif k == 1:
            pair(p, u, 1)
        else:
            pair(p, u, 2)
    else:
        [
            None,
            overview,
            distance,
            fit,
            dataset,
            network,
            reader,
            test,
            stress,
            research,
        ][s](p, k, u)
    return p
