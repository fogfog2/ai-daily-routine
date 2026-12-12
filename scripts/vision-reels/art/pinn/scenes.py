"""Forty views of one controlled heat equation experiment."""

from functools import lru_cache

import numpy as np
from base import (
    ACCENTS,
    BG,
    BLUE,
    DATA,
    ERRORS,
    GRID,
    HOT,
    INK,
    MEANS,
    MINT,
    MODELS,
    NAMES,
    OBS,
    PALE,
    PAPER,
    POINTS,
    PURPLE,
    REF,
    TEAL,
    TIME,
    WARM,
    D,
    L,
    M,
    X,
    arrow,
    axial,
    box,
    circle,
    dot,
    flow,
    legend,
    line,
    measure,
    middle,
    poly,
    rig,
    strip,
    temperature,
    txt,
)
from PIL import Image


def cap(p, s, y=62, col=INK, sz=38):
    txt(p, 490, y, s, sz, col, "b", "m", 934)


def equation(p, s, y, col=INK, sz=42):
    txt(p, 490, y, s, sz, col, "mb", "m", 922)


@lru_cache(4)
def top(k):
    return rig(952, 328, 0, 0, 148, k, 0, 3)


def intro(p, k, u):
    if k <= 1:
        if k == 0:
            middle(p, rig(968, 605, 30 - 20 * u, 49 - 14 * u, 151 - 7 * u, 0), 490, 358)
            cap(p, "20초가 되면 한가운데는 몇 도일까?", 783, INK, 44)
            equation(p, "x = 50 mm       T = ?", 892, TEAL)
        else:
            middle(
                p,
                rig(
                    966,
                    505,
                    10 * (1 - u),
                    35 * (1 - u),
                    144 + 4 * u,
                    min(1, u * 1.6),
                    0,
                ),
                490,
                300,
            )
            cap(p, "가열 직후의 온도 분포  /  °C", 658)
            legend(p, 100, 753, 780, 32)
            cap(p, "색은 계산한 온도입니다", 903, M, 32)
    if k == 2:
        x = 121
        y = 185
        w = 794
        h = 534
        cap(p, "한가운데 온도  /  °C")
        axial(p, x, y, w, h)
        col = poly(p, x, y, w, h, REF[:, 50], 80, INK, 0.3 * min(1, u * 2.1))
        dot(p, *col, TEAL, 14)
        if u > 0.47:
            txt(p, x + w * 0.65, 430, "?", 126, TEAL, "en")
        cap(p, "시간  /  초", 852, M)
    if k == 3:
        middle(p, top(0), 490, 172)
        for i, (s, c, fill) in enumerate(
            [("온도 기록", HOT, WARM), ("열전도 방정식", TEAL, PALE)]
        ):
            x = 256 + 468 * i
            box(p, x - 210, 422, 420, 125, fill)
            txt(p, x, 484, s, 42, c)
            flow(p, (x, 572), (420 + i * 140, 728), u, c)
        box(p, 187, 761, 606, 128, D)
        cap(p, "온도를 예측하는 신경망", 824, PAPER, 43)


def setup(p, k, u):
    if k < 2:
        middle(p, top(1), 490, 271)
        for j in (0, 1):
            cx = 118 + 744 * j
            txt(p, cx, 510, "20°C", 45, BLUE, "mb")
            arrow(p, (cx, 464), (cx, 385), BLUE)
        if k == 0:
            line(p, (168, 648), (812, 648), INK, 3)
            for x in (168, 812):
                line(p, (x, 620), (x, 674), INK, 4)
            equation(p, "100 mm", 725)
            cap(p, "양 끝의 온도를 고정", 883, TEAL)
        else:
            strip(p, 126, 704, 728, 86, REF[0])
            for yy in [685, 810]:
                line(p, (118, yy), (862, yy), M, 6)
                for x in range(125, 865, 30):
                    line(p, (x, yy), (x + 15, yy - 15), M, 3)
            for x1, x2 in [(367, 148), (417, 841)]:
                flow(p, (x1, 747), (x2, 747), u, INK, 6)
            cap(p, "옆면 단열  ·  열의 이동 방향", 889)
        return
    middle(p, top(1), 490, 175)
    if k == 2:
        cap(p, "시작 시각  ·  온도 / °C", 408)
        axial(p, 111, 502, 790, 305, "x", lo=20)
        for j, (x, _, v) in enumerate(OBS[:9]):
            if u * 12 >= j:
                dot(p, 111 + 7.9 * x, 502 + 305 * (80 - v) / 60, HOT, 14)
        if u > 0.4:
            txt(p, 510, 485, "70°C", 34, HOT, "mb")
        cap(p, "위치 / mm", 913, M, 31)
    else:
        for i, v in enumerate((20, 50, 80)):
            xx = 297 + 193 * i
            line(p, (xx, 224), (xx, 398), INK, 3)
            txt(p, xx, 442, f"{v} mm", 35, INK, "mb")
        for j in range(3):
            y = 541 + j * 113
            txt(p, 108, y, f"{2 + 2 * j}초", 36)
            for i in range(3):
                x = 297 + 193 * i
                box(p, x - 92, y - 48, 184, 96, PAPER)
                if u * 12 >= j * 3 + i:
                    txt(p, x, y, f"{OBS[9 + 3 * j + i, 2]:.1f}°C", 33, TEAL, "mb")
        cap(p, "처음 9개  +  추가 9개  =  총 18개", 902, INK, 38)


def network(p, k, u):
    if k == 3:
        return timeline(p, u, -1)
    if k == 2:
        middle(p, top(1), 490, 177)
        cap(p, "시작 시각  ·  온도 / °C", 409)
        axial(p, 111, 502, 790, 305, "x", lo=0)
        arr = DATA["steps_0"]
        j = min(5, int(6 * u))
        poly(p, 111, 502, 790, 305, arr[j, 0], 80, HOT)
        for x, _, v in OBS[:9]:
            dot(p, 111 + 7.9 * x, 502 + 305 * (80 - v) / 80, TEAL, 12)
        cap(
            p,
            "관측점과 학습 중 예측선    /    " + str(DATA["steps"][j]) + "회",
            916,
            M,
            34,
        )
        return
    t = round(6 * u, 1) if not k else 6
    x = round(20 + 30 * u) if not k else 50
    cap(p, "위치와 시각이 입력입니다")
    for j, (xx, s) in enumerate([(266, f"{x} mm"), (714, f"{t:.1f} s")]):
        box(p, xx - 182, 150, 364, 114, PALE)
        txt(p, xx, 209, s, 45, TEAL, "mb")
    for i in range(8):
        xx = 147 + 98 * i
        for xx0 in (266, 714):
            line(p, (xx0, 267), (xx, 435), L, 3)
        for m in range(8):
            line(p, (xx, 435), (147 + 98 * m, 581), L, 2)
        line(p, (xx, 581), (490, 765), L, 3)
    for i in range(8):
        for j, yy in enumerate((435, 581)):
            col = TEAL if i == int(u * 8) % 8 else INK
            dot(p, 147 + 98 * i, yy, col, 20)
    box(p, 217, 762, 546, 124, D)
    val = temperature(t, MODELS[0])[x]
    if k:
        equation(p, f"T = {val:.2f} °C", 825, MINT, 50)
    else:
        cap(p, "예측 온도", 825, PAPER)
    cap(p, "은닉층 2개  ·  각 층 32개 중 일부만 표시", 939, M, 28)


def timeline(p, u, j):
    x = 106
    y = 206
    w = 802
    h = 522
    if j == -1:
        cap(p, "같은 관측값으로 학습한 다섯 개의 예측")
    elif j == -2:
        cap(p, "해석식으로 계산한 기준 온도")
    else:
        cap(
            p,
            ["관측만 사용", "알맞은 열확산율", "절반의 열확산율"][j] + "   /   첫 실행",
            col=ACCENTS[j],
        )
    txt(p, x, 152, "온도  /  °C", 31, M, "b", "l")
    txt(p, 898, 152, "6초 이후", 31, M, "b", "r")
    axial(p, x, y, w, h)
    if j != -1:
        poly(p, x, y, w, h, REF[:, 50], 80, INK, 1, 5)
    if j == -1:
        for s in range(570, 575):
            xy = poly(
                p,
                x,
                y,
                w,
                h,
                GRID[s, 0][:, 50],
                80,
                [HOT, PURPLE, TEAL, BLUE, "#A76503"][s - 570],
                0.3 + 0.7 * u,
                5,
            )
            dot(p, *xy, INK, 8)
    elif j == -2:
        xy = poly(p, x, y, w, h, REF[:, 50], 80, TEAL, u, 7)
        dot(p, *xy, TEAL, 13)
    else:
        xy = poly(p, x, y, w, h, MODELS[j][:, 50], 80, ACCENTS[j], u, 8)
        dot(p, *xy, ACCENTS[j], 11)
    for r in OBS:
        if r[0] == 50:
            dot(p, x + r[1] * w / 20, y + (80 - r[2]) * h / 80, INK, 11)
    txt(p, 490, 829, "시간 / 초", 31, M)
    if j == -1:
        cap(p, "점은 50 mm 위치에서의 온도 기록", 918, M, 32)
    elif j == -2:
        equation(
            p,
            f"t = {20 * u:4.1f} s     T = {temperature(u * 20)[50]:4.1f} °C",
            915,
            TEAL,
            38,
        )
    else:
        txt(p, 263, 916, "기준  30.3°C", 40, INK)
        txt(p, 710, 916, f"예측  {MODELS[j][-1, 50]:.1f}°C", 40, ACCENTS[j])


def physics(p, k, u):
    x = 107
    y = 206
    w = 806
    h = 425
    t = u * (5 if k == 0 else 3.6)
    row = temperature(t)
    a = 35 if k == 0 else 80
    cap(p, "위치에 따른 온도  /  °C")
    axial(p, x, y, w, h, "x", lo=20)
    poly(p, x, y, w, h, REF[0], 80, L, 1, 5, 20)
    poly(p, x, y, w, h, row, 80, INK, 1, 7, 20)
    xx = x + w * a / 100
    yy = y + h * (80 - row[a]) / 60
    dot(p, xx, yy, HOT, 16)
    txt(p, xx, yy - 61, f"{row[a]:.1f}°C", 38, HOT, "mb")
    if k >= 2:
        for side in [-1, 1]:
            stop = a + side * 9
            line(
                p,
                (xx, yy),
                (x + w * stop / 100, y + h * (80 - row[stop]) / 60),
                TEAL,
                6,
            )
    if k == 3:
        cap(p, "온도 변화율  =  열확산율  ×  온도 곡선의 휘어짐", 824, TEAL, 37)
        cap(p, "열원과 옆면 손실이 없는 균일한 막대", 918, M, 30)
    else:
        strip(p, x, 755, w, 65, row)
        if k == 0:
            for dx in (-150, 160):
                flow(p, (xx, 787), (xx + dx, 787), u, INK, 7)
        elif k == 2:
            flow(p, (xx - 215, 786), (xx - 12, 786), u, INK, 9)
            flow(p, (xx + 16, 786), (xx + 108, 786), u, INK, 4)
        cap(p, f"{a} mm 지점    /    {t:.1f}초", 906, M, 39)


def domain(p, u, kind):
    x = 110
    y = 157
    w = 799
    h = 599
    cap(p, "위치 / mm    ×    시간 / 초")
    box(p, x, y, w, h, PAPER)
    box(p, x, y, w, h * 0.7, PALE)
    for j in range(6):
        xx = x + j * w / 5
        line(p, (xx, y), (xx, y + h), L, 2)
        txt(p, xx, 812, j * 20, 30, M, "mono")
    for j in range(0, 21, 2):
        yy = y + h - h * j / 20
        line(p, (x, yy), (x + w, yy), L, 2)
        txt(p, 72, yy, j, 29, M, "mono")
    line(p, (x, y + 0.7 * h), (x + w, y + 0.7 * h), M, 4)

    def point(a, b):
        return x + a * w / 100, y + h - b * h / 20

    if kind == 2:
        count = int(6930 * u)
        for j in range(70):
            span = min(99, max(0, count - 99 * j))
            if span:
                y1 = y + h * (69 - j) / 100
                for i in range(span):
                    box(p, x + (i + 1) * w / 100 - 2, y1 - 2, 4, 4, TEAL)
    if kind == 1:
        for a, b in POINTS[: int(256 * u)]:
            dot(p, *point(a, b), TEAL, 7)
    for a, b, _ in OBS:
        dot(p, *point(a, b), HOT, 11)
    if kind == 0:
        xx, yy = point(40, 12)
        line(p, (x, yy), (xx, yy), INK, 3)
        line(p, (xx, yy), (xx, y + h), INK, 3)
        circle(p, xx, yy, 35 - 18 * u, None, TEAL, 6)
        dot(p, xx, yy, TEAL, 10)
    cap(
        p,
        [
            "선택한 자리   40 mm  ·  12초",
            "주황  관측값 18개     청록  방정식 검사점",
            "관측이 끝난 뒤    99 × 70 = 6,930곳",
        ][kind],
        910,
        INK,
        35,
    )


def residual(p, k, u):
    if k == 0:
        return domain(p, u, 0)
    t = 12
    a = 40
    val, dt, cur = measure(a, t)
    cap(p, "학습한 신경망에서 계산한 값")
    box(p, 74, 135, 832, 132, D)
    equation(p, f"40 mm    12 s     {val:.2f} °C", 202, MINT)
    for j, label in enumerate(["시간 변화율", "공간에서의 휘어짐"]):
        x = 260 + 460 * j
        flow(p, (430 + j * 120, 287), (x, 377), u)
        txt(p, x, 442, label, 36)
        txt(p, x, 524, [f"{dt:+.4f}", f"{cur:+.6f}"][j], 52, [HOT, TEAL][j], "mb")
        txt(p, x, 584, ["°C / s", "°C / mm²"][j], 34, M, "mono")
    if k == 1:
        cap(p, "같은 함수를 서로 다른 변수로 미분", 811, TEAL, 39)
    else:
        line(p, (69, 665), (913, 665), L, 3)
        cap(p, "휘어짐  ×  열확산율 80 mm²/s", 736, TEAL, 38)
        if k == 2:
            equation(p, f"{cur:+.6f} × 80 = {cur * 80:+.4f} °C/s", 850, INK, 37)
        else:
            equation(p, f"{dt:+.4f} - ({cur * 80:+.4f})", 821, INK, 42)
            cap(p, f"잔차  {dt - 80 * cur:+.4f} °C/s", 915, HOT, 41)


def training(p, k, u):
    if k == 1:
        return domain(p, u, 1)
    if k == 0:
        cap(p, "신경망의 숫자를 조정하는 두 단서")
        for j, t in enumerate(["관측 온도와의 차이", "방정식의 잔차"]):
            x = 258 + 465 * j
            c = [HOT, TEAL][j]
            box(p, x - 217, 191, 434, 171, [WARM, PALE][j])
            txt(p, x, 248, t, 36, c)
            txt(p, x, 315, ["온도 기록 18개", "검사점 256개"][j], 31, INK)
            flow(p, (x, 390), (x, 505), u, c)
            txt(p, x, 568, ["평균 제곱", "평균 제곱 × 0.1"][j], 38, c)
            arrow(p, (x, 628), (450 + 80 * j, 751), c)
        box(p, 198, 772, 584, 121, INK)
        cap(p, "합친 손실을 줄이기", 832, PAPER, 45)
        return
    idx = min(5, int(u * 6))
    row = DATA["steps_80"][idx, 60] if k == 2 else np.full(101, 20)
    cap(p, ("학습 중  ·  12초의 온도 예측" if k == 2 else "막대 전체가 계속 20°C라면"))
    axial(p, 115, 192, 779, 475, "x")
    poly(p, 115, 192, 779, 475, row, 80, TEAL, 1, 7)
    if k == 3:
        for x, _, v in OBS[:9]:
            x = 115 + 7.79 * x
            y = 192 + 475 * (80 - v) / 80
            line(p, (x, 548), (x, 548 - (548 - y) * u), HOT, 5)
            dot(p, x, y, HOT)
        cap(p, "방정식 잔차 0    /    처음 온도와 불일치", 877, HOT, 35)
    else:
        for j, v in enumerate(DATA["steps"]):
            circle(
                p, 123 + j * 146, 806, 13 if j == idx else 7, TEAL if j <= idx else M
            )
            txt(p, 123 + j * 146, 861, v, 28, TEAL if j == idx else M, "mb")
        cap(p, "학습 횟수", 932, M, 31)


def solution(p, u):
    t = u * 20
    cap(p, f"기준 온도 계산    /    {t:.1f}초")
    for j in range(3):
        row = [
            50 * np.sin(np.pi * X / 100) * np.exp(-0.008 * np.pi**2 * t),
            18 * np.sin(2 * np.pi * X / 100) * np.exp(-0.032 * np.pi**2 * t),
            temperature(t) - 20,
        ][j]
        y = 172 + j * 260
        line(p, (126, y + 121), (915, y + 121), L, 4)
        poly(p, 126, y, 789, 242, row, 60, [BLUE, HOT, TEAL][j], 1, 7, -60)
        txt(
            p,
            490,
            y - 31,
            [
                "느리게 줄어드는 성분",
                "빠르게 줄어드는 성분",
                "두 성분을 더한 뒤 20°C를 더함",
            ][j],
            30,
            M,
        )
    strip(p, 126, 878, 789, 68, temperature(t))


def scores(p, k, u):
    if not k:
        return domain(p, u, 2)
    n = 3 if k == 4 else 2
    cap(p, "6초 이후의 평균 절대 오차  /  °C", 63)
    for j in range(n):
        y = 155 + 250 * j
        txt(p, 88, y + 10, NAMES[j], 40, INK, "b", "l")
        if k > j + 1 or k == 4:
            value = MEANS[j, 1]
            txt(
                p,
                887,
                y + 10,
                f"{value:.3f} °C" if j == 1 else f"{value:.2f} °C",
                46,
                ACCENTS[j],
                "mb",
                "r",
            )
        for m in range(7):
            xx = 103 + m * 129
            line(p, (xx, y + 70), (xx, y + 184), L, 2)
            if j == n - 1:
                txt(p, xx, y + 212, str(m), 27, M, "mono")
        for i, v in enumerate(ERRORS[j]):
            xx = 103 + 129 * v
            if k != 1 or u * 5 >= i:
                dot(p, xx, y + 79 + 23 * i, ACCENTS[j], 11)
        if k > j + 1 or k == 4:
            xx = 103 + 129 * MEANS[j, 1]
            line(p, (xx, y + 63), (xx, y + 183), ACCENTS[j], 4)
    if n < 3:
        cap(p, "점 하나는 한 번의 학습 결과입니다", 775, M, 35)
        cap(
            p,
            "세로선은 다섯 번의 평균입니다"
            if k != 1
            else "같은 관측값  ·  다른 초기 가중치",
            870,
            TEAL,
            35,
        )
    else:
        cap(p, "재료의 열확산율을 절반으로 가정한 경우", 931, PURPLE, 31)


def closing(p, k, u):
    if k == 2:
        return solution(p, u)
    if k == 3:
        middle(p, rig(966, 565, 22 - 12 * u, 46 - 8 * u, 148, u, 20), 490, 329)
        cap(p, "20초 뒤 한가운데의 기준 온도", 732, INK, 41)
        equation(p, "30.3 °C", 861, TEAL, 97)
    elif not k:
        cap(p, "어느 쪽이 미지수일까?")
        for j, tag in enumerate(["정문제   /   이번 실험", "역문제   /   응용 예시"]):
            y = 218 + 405 * j
            c = [TEAL, PURPLE][j]
            txt(p, 76, y, tag, 38, c, "b", "l")
            for m, text in enumerate(["열확산율", "온도 기록" if j else "온도 분포"]):
                x = 248 + 484 * m
                box(p, x - 182, y + 81, 364, 153, PALE if j == 0 else WARM)
                txt(p, x, y + 156, text, 43)
            flow(p, ((451, 530)[j], y + 157), ((530, 451)[j], y + 157), u, c)
    else:
        cap(p, "서로 다른 열확산율로 계산한 예시")
        axial(p, 111, 187, 786, 467)
        for j, a in enumerate([40, 80, 120]):
            c = [PURPLE, TEAL, HOT][j]
            values = 20 + 50 * np.exp(-a * np.pi**2 * TIME / 10000)
            poly(p, 111, 187, 786, 467, values, 80, c, u)
            txt(p, 198 + j * 292, 809, f"{a} mm²/s", 34, c, "mb")
        dot(p, 111, 187 + 467 / 8, INK, 16)
        cap(p, "시작 온도 하나만으로는 구별할 수 없습니다", 913, M, 33)


def scene(s, k, u):
    p = Image.new("RGB", (980, 970), BG)
    if s <= 5:
        [intro, setup, network, physics, residual, training][s](p, k, u)
    if s == 6:
        if k == 0:
            solution(p, u)
        else:
            timeline(p, u, [-2, -2, 0, 1][k])
    if s == 7:
        scores(p, k, u)
    if s == 8:
        if k == 0:
            cap(p, "열확산율을 바꿔 다시 학습")
            for j, alpha in enumerate((80, 40)):
                y = 201 + j * 369
                txt(p, 490, y, f"{alpha} mm²/s", 60, [TEAL, PURPLE][j], "mb")
                t = 20 * u
                row = (
                    20
                    + 50
                    * np.sin(np.pi * X / 100)
                    * np.exp(-alpha * np.pi**2 * t / 10000)
                    + 18
                    * np.sin(2 * np.pi * X / 100)
                    * np.exp(-4 * alpha * np.pi**2 * t / 10000)
                )
                strip(p, 83, y + 88, 814, 100, row)
            cap(p, f"각 가정에서의 해석해   /   {t:.1f}초", 890, M, 33)
        if k == 1:
            timeline(p, u, 2)
        if k == 2:
            scores(p, 4, u)
        if k == 3:
            middle(p, rig(968, 603, 12 + 10 * u, 34 + 12 * u, 146, 0), 490, 323)
            cap(p, "실물에선 확인할 조건이 더 많습니다", 736)
            cap(p, "옆면의 열 손실    ·    측정 잡음", 863, HOT)
    if s == 9:
        closing(p, k, u)
    return p
