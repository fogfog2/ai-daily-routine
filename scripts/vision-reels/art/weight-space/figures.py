"""Publication plates using the actual geometry, trained weights and trial results."""

import math

import numpy as np
from base import (
    GEO,
    HOT,
    INFO,
    INK,
    OUT,
    PAPER,
    PERM,
    REC,
    TEAL,
    WORK,
    G,
    L,
    M,
    R,
    Z,
    box,
    circle,
    field,
    heat,
    line,
    middle,
    outline,
    scale_bar,
    stamp,
    txt,
)
from camera import cad
from PIL import Image


def sheet(n, heading, label):
    p = Image.new("RGB", (3000, 1750), PAPER)
    txt(p, 78, 87, f"FIG. {n:02d}     /     WEIGHT SPACE LEARNING", 41, TEAL, "mb", "l")
    txt(p, 2920, 87, label, 41, M, "mono", "r")
    line(p, (78, 156), (2922, 156), INK, 5)
    txt(p, 77, 270, heading, 84, INK, "b", "l", 2832)
    return p


def save(p, n):
    p.save(OUT / f"figure-{n}.png", dpi=(400, 400))
    p.resize((1050, 613), Image.Resampling.LANCZOS).save(WORK / f"f{n}.jpg", quality=95)


def label(p, x, tag, t, col=INK):
    stamp(p, x, 394, tag, col, 49)
    txt(p, x + 122, 430, t, 53, col, "b", "l", 1060)


def geometry():
    p = sheet(1, "면적이 같은 두 구멍을 거리로 기록하기", "SYNTHETIC GEOMETRY   /   mm")
    for i in range(2):
        x = [78, 1050][i]
        tag = "AB"[i]
        label(p, x, tag, ["원형 구멍  ·  480", "긴 구멍  ·  481"][i])
        p.paste(cad(GEO[480 + i], 918, 809, 25, 39, 99, ss=4), (x, 522))
        v = [f"지름  {R * 2:.2f} mm", f"전체 길이  {2 * (G[4] + G[5]):.2f} mm"][i]
        txt(p, x + 459, 1423, v, 49)
        v = [f"면적  {math.pi * R**2:.1f} mm²", f"폭  {2 * G[5]:.2f} mm"][i]
        txt(p, x + 459, 1522, v, 44, M, "r")
    label(p, 2054, "C", "긴 구멍의 부호 거리", TEAL)
    middle(p, field(810), 2485, 927)
    for xy, letter in [((2135, 586), "+"), ((2507, 939), "−")]:
        circle(p, *xy, 46, INK)
        txt(p, *xy, letter, 57, PAPER, "b")
    line(p, (2129, 1266), (2331, 1266), PAPER, 10)
    txt(p, 2230, 1205, "10 mm", 42, PAPER, "mb")
    scale_bar(p, 2116, 1406, 750, 42)
    txt(p, 2488, 1548, "등고선 간격  2 mm", 42, M, "r")
    line(p, (78, 1602), (2922, 1602), L, 4)
    txt(
        p,
        78,
        1670,
        "가상 금속판  72 × 56 × 9 mm     /     두 구멍의 면적  334.0 mm²     /     학습 영역  중앙 40 × 40 mm     /     검은 선  거리 0",
        43,
        M,
        "r",
        "l",
        2840,
    )
    save(p, 1)


def swap():
    p = sheet(
        2,
        "뉴런을 옮길 때 어떤 연결을 함께 옮겨야 할까?",
        "TEST MODEL 481   /   24 HIDDEN UNITS",
    )
    mae, _, broken, _ = INFO["case_metrics"]
    for j, mode in enumerate(("fit", "perm", "broken")):
        x = 105 + 966 * j
        cx = x + 427
        col = (INK, TEAL, HOT)[j]
        label(
            p,
            x,
            "ABC"[j],
            ["학습 직후", "네 계수 함께 이동", "출력 연결만 이동"][j],
            col,
        )
        z = Z[481].copy()
        if j == 1:
            z = z[PERM]
        if j == 2:
            z[:, 3] = z[PERM, 3]
        for i, s in enumerate(["wx", "wy", "b", "v"]):
            txt(p, x + 59, 542 + 43 * i, s, 38, M, "mb", "r")
        heat(p, z.T, x + 83, 520, 768, 172, 1.32, 2)
        line(p, (x + 83, 649), (x + 850, 649), INK, 3)
        middle(p, field(655, mode), cx, 1074)
        outline(p, cx, 1074, 655, G, PAPER, 5, 1, True)
        txt(
            p,
            cx,
            1469,
            [
                "설계 대비 평균 절대 오차",
                "원본 대비 최대 절대 변화",
                "원본 대비 평균 절대 변화",
            ][j],
            40,
            M,
            "r",
        )
        txt(
            p,
            cx,
            1552,
            [f"{mae:.3f} mm", "< 0.000006 mm", f"{broken:.2f} mm"][j],
            64,
            col,
            "mb",
        )
    line(p, (78, 1611), (2922, 1611), L, 4)
    txt(
        p,
        78,
        1670,
        "계수의 열 하나가 뉴런 하나입니다.  파랑은 음수, 주황은 양수입니다.  검은 선은 예측 경계, 흰 점선은 설계 경계입니다.",
        43,
        M,
        "r",
        "l",
        2840,
    )
    save(p, 2)


def results():
    p = sheet(
        3, "정답률과 판정이 바뀐 비율을 따로 읽기", "120 HELD-OUT MODELS   /   5 SEEDS"
    )
    label(p, 83, "A", "원형과 긴 구멍을 구별한 비율")
    label(p, 1595, "B", "뉴런 순서를 바꾼 뒤의 판정")
    line(p, (1504, 398), (1504, 1548), L, 4)
    top = 665

    def y(v):
        return top + (100 - v) * 12.2

    txt(p, 82, 550, "정답률  /  %", 41, M, "r", "l")
    for v in range(50, 101, 10):
        line(p, (216, y(v)), (1414, y(v)), L, 4)
        txt(p, 185, y(v), str(v), 41, M, "mono", "r")
    for j, name in enumerate(["한 줄로 펼침", "뉴런별 묶음"]):
        c = [HOT, TEAL][j]
        x = 515 + j * 605
        rec = REC[j * 5 : j * 5 + 5]
        scores = [r["correct"] / 1.2 for r in rec]
        mean = np.mean(scores)
        line(p, (x - 201, y(mean)), (x + 201, y(mean)), c, 6)
        for i, a in enumerate(scores):
            circle(p, x + (i - 2) * 75, y(a), 23, c, PAPER, 4)
        txt(p, x, y(mean) - 106, f"{mean:.1f}%", 78, c, "en")
        txt(p, x, 1372, name, 51, INK)
        txt(p, x, 1480, "   ".join(str(r["correct"]) for r in rec), 42, M, "mb")
        top2 = 564 + j * 533
        n = sum(r["flips"] for r in rec)
        txt(p, 1604, top2, name, 51, INK, "b", "l")
        txt(p, 2910, top2, f"{n / 12000:.1%}", 76, c, "en", "r")
        for i in range(100):
            h = 1604 + i % 20 * 66
            k = top2 + 90 + i // 20 * 54
            box(p, h, k, 55, 43, "#D9E1E2")
            t = min(1, max(0, 100 * n / 12000 - i))
            if t > 0:
                box(p, h, k, t * 55, 43, c)
        txt(p, 1604, top2 + 412, f"판정 변경   {n:,} / 12,000회", 46, c, "b", "l")
    line(p, (78, 1597), (2922, 1597), L, 4)
    txt(
        p,
        78,
        1670,
        "A   점은 초기값별 결과, 가로선은 평균, 아래 숫자는 정답 수입니다.      B   한 칸은 1%입니다. 같은 모델을 20번씩 재배열했습니다.",
        42,
        M,
        "r",
        "l",
        2840,
    )
    save(p, 3)


if __name__ == "__main__":
    geometry()
    swap()
    results()
