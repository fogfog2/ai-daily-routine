"""Motion and scientific illustrations, synchronized to the individual sentences."""

import math
from graphics import (
    BENCH,
    BG,
    BLUE,
    D,
    DATA,
    HOT,
    INK,
    Image,
    ImageDraw,
    L,
    M,
    MINT,
    PALE,
    PAPER,
    TEAL,
    V,
    WARM,
    box,
    circle,
    ease,
    lerp,
    line,
    lru_cache,
    txt,
)
from math import sin, cos
from functools import lru_cache


def track(im, p, q, t, col=TEAL, w=5, r=11):
    line(im, p, q, L, w)
    point = lambda t: tuple(lerp(x, y, t) for x, y in zip(p, q))
    line(im, p, point(t), col, w)
    if r:
        circle(im, *point(t), r, col)


def vector(im, x, y, a, b, c, w=8, head=25):
    if math.hypot(b - y, a - x) < 8:
        circle(im, x, y, 7, c)
        return
    u = math.atan2(b - y, a - x)
    line(im, (x, y), (a - 4 * cos(u), b - 4 * sin(u)), c, w)
    ImageDraw.Draw(im).polygon(
        [
            (a, b),
            *[(a - head * cos(u + i), b - head * sin(u + i)) for i in (0.48, -0.48)],
        ],
        c,
    )


def badge(im, x, y, w, st, c=TEAL, bg=PALE, size=35, h=78):
    ImageDraw.Draw(im).rounded_rectangle(
        (x - w / 2, y - h / 2, x + w / 2, y + h / 2), 14, fill=bg
    )
    txt(im, x, y, st, size, c, "b", "m", w - 20)


@lru_cache(30)
def still(kind, w):
    from studio import render

    return render(kind, w, int(w * 0.65), 18, 11, 1970, ss=3)[0]


def model(im, x, y, w, kind="bike", az=None, alpha=1):
    if az is None:
        a = still(kind, w)
    else:
        from studio import render

        a, _ = render(kind, w, int(w * 0.65), az, 11, 1970, ss=2)
    im.paste(
        a,
        (round(x - a.width / 2), round(y - a.height / 2)),
        a if alpha == 1 else a.getchannel("A").point(lambda v: v * alpha),
    )


def road(im, t):
    d = ImageDraw.Draw(im)
    for y in [533, 569, 632]:
        d.line([0, y, 980, y], L, 2)
    d.polygon([(0, 679), (980, 679), (980, 810), (0, 810)], fill="#DFE6E6")
    for i in range(-1, 7):
        x = i * 190 - 125 * t
        box(im, x, 736, 108, 11, PAPER)
    d.line([0, 693, 980, 693], PAPER, 5)
    d.line([0, 797, 980, 797], PAPER, 5)


def opening(im, k, u):
    if k == 4:
        for j, (kind, col, label) in enumerate(
            [("bike", HOT, "억제할 대상"), ("moto", TEAL, "보존할 대상")]
        ):
            y = 236 + 492 * j
            model(im, 605, y, 653, kind, 22 - 15 * u)
            txt(im, 22, y - 37, label, 36, col, "b", "l")
            txt(im, 22, y + 39, ["자전거", "오토바이"][j], 58, INK, "b", "l")
        line(im, (0, 487), (980, 487), L)
        return
    road(im, u if k == 0 else 1)
    txt(
        im,
        490,
        70,
        "“자전거를 그려 줘”" if k < 2 else "“페달과 체인으로 움직이는 탈것”",
        51,
        INK,
    )
    if k == 0:
        model(im, 490, 492, 854, az=26 - 9 * u, alpha=1 - ease((u - 0.32) / 0.52))
    if k == 1:
        txt(im, 490, 402, "?", 213, TEAL, "en")
    if k >= 2:
        model(
            im,
            490,
            492,
            854,
            az=17 - 11 * u if k == 2 else 6 + 15 * u,
            alpha=ease(u * 3) if k == 2 else 1,
        )
    badge(
        im,
        490,
        899,
        660,
        [
            "이름으로 요청",
            "빈 도로 한 장으로 충분할까?",
            "이름 없이 묘사",
            "다시 그릴 수 있다면?",
        ][k],
        HOT if k >= 2 else TEAL,
        WARM if k >= 2 else PALE,
        40,
        92,
    )


def pipeline(im, k, u):
    txt(im, 490, 73, "문장     “도로 위의 자전거”", 48)
    for i, st in enumerate(["도로", "위의", "자전거"]):
        x = 180 + 310 * i
        a = ease(3 * u - i * 0.6) if k == 1 else 1
        badge(
            im,
            x,
            207,
            272,
            st,
            HOT if i == 2 else INK,
            WARM if i == 2 else "#E7EBEB",
            42,
            96,
        )
        track(im, (x, 260), (x, 340), a, HOT if i == 2 else TEAL)
        for j in range(7):
            box(
                im,
                x - 121 + j * 35,
                354,
                31,
                65,
                (HOT if i == 2 else TEAL)
                if a > j / 7 and j not in [[3, 6], [1, 5], [0, 3]][i]
                else L,
            )
    badge(
        im,
        490,
        516,
        915,
        [
            "편집 위치 A    /    토큰 임베딩",
            "토큰별로 표에서 한 행을 읽기",
            "텍스트 인코더    /    문맥 반영",
            "문맥 벡터를 매 단계에 전달",
        ][k],
        PAPER,
        D,
        41,
        94,
    )
    for i in range(3):
        x = 180 + 310 * i
        track(im, (x, 564), (x, 652), u if k == 2 else 1, TEAL, 5)
        for j in range(7):
            box(
                im,
                x - 121 + j * 35,
                662,
                31,
                64,
                (
                    [TEAL, HOT, BLUE, L, INK, L, TEAL][(j + 2 * i) % 7]
                    if k != 2 or u > j / 10
                    else L
                ),
            )
    for i in range(3):
        x = 180 + 310 * i
        track(im, (x, 741), (x, 824), u * 3 % 1 if k == 3 and u < 0.97 else 1)
    badge(
        im,
        490,
        882,
        915,
        [
            "편집 위치 B    /    교차 어텐션",
            "다음 단계    /    텍스트 인코더를 거친 조건",
            "문맥이 담긴 조건 벡터",
            "U-Net    /    교차 어텐션",
        ][k],
        TEAL,
        PALE,
        43,
        105,
    )


def attention(im, k, u):
    if k == 0:
        from studio import render

        a, p = render(
            "bike",
            980,
            769,
            22 - 10 * u,
            12,
            1950 - 1330 * u,
            (0, 510 - 302 * u, 90 * u),
            ss=2,
        )
        im.paste(a, (0, 22), a)
        x, y, _ = p((9, 161, 127))
        y += 22
        circle(im, x, y, 31 + 23 * u, None, TEAL, 6)
        line(im, (x, y + 31 + 23 * u), (x, 823), TEAL, 4)
        badge(im, x, 873, 385, "한 위치의 질문 Q", PAPER, TEAL, 39, 87)
        return
    badge(im, 490, 80, 595, "Q    /    이미지의 한 위치", PAPER, D, 42, 115)
    for j, (v, st) in enumerate(
        zip(DATA["attention_example"]["weights"], ["페달", "도로"])
    ):
        x = 253 + 474 * j
        c = [HOT, TEAL][j]
        track(im, (490, 138), (x, 276), ease(1.5 * u) if k == 1 else 1, c, 5)
        badge(im, x, 332, 349, "K    /    " + st, c, [WARM, PALE][j], 44, 105)
        track(im, (x, 395), (x, 572), 1, c, 5)
        if k >= 2:
            a = ease(2 * u) if k == 2 else 1
            box(im, x - 169, 428, 338, 90, PAPER)
            box(im, x - 169, 428, round(338 * v * a), 90, [WARM, PALE][j])
            txt(im, x, 473, f"{v:.0%}", 62, c, "en")
        badge(im, x, 623, 355, "V    /    " + st, PAPER, c, 42, 101)
        for n in range(7):
            t = int(ease(u * 1.4) * 7) if k == 3 else 7 if k == 4 else 0
            box(
                im,
                x - 155 + n * 46,
                695,
                36,
                40,
                ([BLUE, INK, L][(n + j) % 3] if n < t else [c, L, c][(n + j) % 3]),
            )
        track(im, (x, 746), (490, 836), u if k == 2 else 1, c, round(v * 21))
    badge(
        im,
        490,
        898,
        821,
        [
            "",
            "쿼리와 키를 비교",
            "출력 = 0.8 × V페달 + 0.2 × V도로",
            "비율 고정   /   전달할 내용만 수정",
            "다음 층의 입력은 달라짐",
        ][k],
        PAPER,
        D,
        42,
        106,
    )


def patches(im, k, u):
    badge(im, 490, 69, 884, "A    /    임베딩 표의 행을 수정", INK, "#E4EBEB", 43, 100)
    for i, s in enumerate(["bicycle", "bike", "pedal", "chain"]):
        y = 200 + i * 112
        col = HOT if i < 2 else TEAL
        active = k == 0 or (k == 1 and i < 2) or (k == 2 and i > 1)
        txt(im, 45, y, s, 47, col if active else M, "mb", "l")
        for j in range(9):
            x = 305 + j * 69
            zero = i < 2 and (k == 2 or (k == 1 and j < round(9 * ease(u * 1.5))))
            box(
                im,
                x,
                y - 37,
                60,
                74,
                PAPER
                if zero
                else (col if active else L)
                if (j + i) % 4 != 0
                else "#DCE5E6",
            )
            if zero:
                txt(im, x + 30, y, "0", 40, HOT, "mb")
        if k == 2 and i >= 2:
            track(im, (303, y + 43), (917, y + 43), ease(2 * u - (i - 2) * 0.5), TEAL)
    line(im, (18, 630), (962, 630), L)
    badge(
        im,
        490,
        719,
        884,
        "B    /    문맥에서 공통 방향을 찾아 편집",
        PAPER if k == 3 else INK,
        D if k == 3 else "#E4EBEB",
        42,
        100,
    )
    for i in range(4):
        x = 90 + i * 58
        line(im, (x, 932), (x + 113, 804), HOT, 10)
    track(im, (427, 870), (579, 870), ease(u * 2) if k == 3 else 1)
    for i in range(4):
        x = 640 + i * 60
        line(im, (x, 932), (x + 113, 804 + round(96 * u if k == 3 else 0)), TEAL, 10)


def plot(im, k, s, u):
    if s == 5 and k == 2:
        for j, (mode, st) in enumerate(
            [("diagonal", "대각선 전체"), ("protected", "세로축만")]
        ):
            x = 239 + 502 * j
            badge(im, x, 70, 443, st, PAPER, D if not j else TEAL, 45, 105)
            row = V[mode][75]
            for h, (label, entry, idx, c) in enumerate(
                [("자전거 세로", "name", 1, HOT), ("오토바이 가로", "related", 0, TEAL)]
            ):
                val = row[entry]["value"][idx]
                y = 250 + 350 * h
                txt(im, x, y, label, 44)
                txt(im, x, y + 114, f"{val:g}", 90, c, "en")
                box(im, x - 195, y + 200, 390, 36, L)
                box(im, x - 195, y + 200, 390 * val * ease(u * 2.5), 36, c)
        line(im, (490, 171), (490, 909), L)
        return
    mode = "diagonal" if s == 4 else "protected"
    a = 0
    if s == 4 and k >= 3:
        a = round(75 * ease(u * 1.35)) if k == 3 else 75
    if s == 5 and k > 0:
        a = round(75 * ease(u * 1.35)) if k in (1, 3) else 75
    if s == 6 and k >= 2:
        a = round(75 * ease(u * 1.35)) if k == 2 else 75
    X, Y, step = 178, 623, 454

    def point(v):
        return (round(X + v[0] * step), round(Y - v[1] * step))

    for m in range(-1, 6):
        x = X + step * m / 4
        if m >= 0:
            line(im, (x, 135), (x, 823), L, 2)
    for m in range(-1, 5):
        y = Y - step * m / 4
        line(im, (115, y), (813, y), L, 2)
    vector(im, 112, Y, 833, Y, M, 4, 20)
    vector(im, X, 823, X, 108, M, 4, 20)
    txt(im, 179, 55, "세로 성분", 36, HOT)
    txt(im, 891, 685, "가로 성분", 34, TEAL)
    for value in (0, 0.5, 1):
        txt(im, X + step * value, Y + 41, str(value), 33, M, "mono")
        if value:
            txt(im, 99, Y - step * value, str(value), 33, M, "mono")
    line(im, point((1, 1)), point((1, 0)), M, 3)
    line(im, point((1, 1)), point((0, 1)), M, 3)
    first = "indirect" if s == 5 and k == 3 else "name"
    other = "shift" if s == 6 and k >= 1 else "related"
    row = V[mode][a]
    for i, (key, col, st) in enumerate(
        [
            (first, HOT, "묘사" if first == "indirect" else "자전거"),
            (other, TEAL, "오토바이"),
        ]
    ):
        head = DATA["inputs"][key]
        target = row[key]["value"]
        if s == 6 and k == 1 and i:
            target = [1, 0.4 * ease(u * 1.5)]
        p = point(head)
        q = point(target)
        if s == 4 and k == 0:
            if i:
                continue
            box(im, 0, 0, 980, 988, BG)
            model(im, 332, 405, 651, "bike", az=27 - 18 * u)
            txt(im, 779, 371, "두 성분", 43, INK)
            txt(im, 779, 447, "(x, y)", 47, HOT, "mb")
            txt(im, 490, 896, "실제 임베딩을 단순화한 예", 39, M)
            return
        if s == 4 and k == 1:
            if i:
                continue
            track(im, (X, Y), (X + step, Y), ease(u * 2.3), TEAL, 14, 13)
            track(im, (X, Y), (X, Y - step), ease(2.3 * u - 1.1), HOT, 14, 13)
            txt(im, 490, 873, "가로   /   두 대상에 공통", 39, TEAL)
            txt(im, 490, 943, "세로   /   자전거에 고유", 39, HOT)
            return
        if s == 4 and k == 2:
            t = ease(u * 2.6 - i * 0.96)
            vector(im, X, Y, *point([v * t for v in target]), col, 10, 33)
        if q != p:
            line(im, (X, Y), p, "#ADBCC2", 6)
            circle(im, *p, 11, PAPER, col, 4)
            line(im, p, q, col, 3)
        if (s, k) != (4, 2):
            vector(im, X, Y, *q, col, 10, 34)
        x = 225 + i * 518
        txt(im, x, 868, st, 38, col)
        txt(
            im,
            x,
            938,
            "(" + ", ".join(f"{v:.3f}".rstrip("0").rstrip(".") for v in target) + ")",
            47,
            INK,
            "mb",
        )
    if s == 5 and k == 0:
        vector(im, 632, 169, 632 - 454 * u, 169, HOT, 8)
        vector(im, X, Y, X, 169, BLUE, 10)
    label = f"α = {a / 100:.2f}" if s != 5 or k != 0 else "잔차"
    badge(im, 788, 58, 313, label, INK, "#E3E9E9", 39, 76)


def search(im, k, u):
    if k == 4:
        txt(im, 490, 84, "개념 하나의 탐색 예산", 47)
        for j in range(6):
            y = 222 + j * 97
            txt(im, 83, y, f"0{j + 1}", 39, M, "mb")
            for i in range(60):
                box(
                    im,
                    161 + i * 13,
                    y - 26,
                    9,
                    52,
                    TEAL if i < 60 * ease(u * 1.65 - 0.09 * j) else L,
                )
        txt(im, 490, 883, "6 × 60 = 최대 360회", 67, TEAL)
        return
    for j, (a, b) in enumerate(
        [
            ("Editor", "가중치 편집 프로그램"),
            ("SD v1.4", "수정한 모델로 이미지 생성"),
            ("Tester", "억제 · 보존 · 화질 확인"),
        ]
    ):
        y = 112 + 266 * j
        active = (
            (k == 0 and j != 1) or (k == 1 and not j) or (k == 2 and j == 2) or k == 3
        )
        box(im, 22, y - 87, 776, 174, D if active else "#DFE7E9")
        txt(im, 61, y - 34, a, 44, MINT if active else TEAL, "mb", "l")
        txt(im, 61, y + 37, b, 43, PAPER if active else M, "b", "l")
        if j < 2:
            track(im, (369, y + 87), (369, y + 179), ease(2 * u - 0.3 * j), TEAL, 6, 12)
    for j, (p, q) in enumerate(
        [((798, 644), (905, 644)), ((905, 644), (905, 112)), ((905, 112), (798, 112))]
    ):
        track(
            im,
            p,
            q,
            ease(3 * u - j) if k == 3 else 0.999,
            HOT if k == 3 else TEAL,
            7,
            10,
        )
    if k == 3:
        txt(im, 490, 801, "이전 가중치에서 다시 분기", 40)
        badge(im, 236, 917, 423, "A    /    이름만 억제", HOT, WARM)
        badge(im, 740, 917, 423, "B    /    새 방향 시험", TEAL, PALE)
    else:
        badge(
            im,
            490,
            875,
            888,
            [
                "GPT-5     /     두 역할",
                "모델 가중치에 직접 적용",
                "생성된 그림을 보고 피드백",
            ][k],
            TEAL,
            PALE,
            44,
            111,
        )


def scores(im, k, u):
    obj = BENCH["objects"]
    if k == 0:
        txt(im, 490, 90, "억제와 보존의 조화평균", 48)
        for i, (label, num, c) in enumerate([("억제", 80, HOT), ("보존", 40, TEAL)]):
            x = 245 + i * 490
            circle(im, x, 353, 166, PAPER, L, 22)
            ImageDraw.Draw(im).arc(
                (x - 166, 187, x + 166, 519),
                -90,
                -90 + 3.6 * num * ease(2 * u),
                fill=c,
                width=22,
            )
            txt(im, x, 300, label, 41, c)
            txt(im, x, 401, num, 90, INK, "en")
        txt(im, 490, 638, "2 × 80 × 40 / (80 + 40)", 56, INK, "mb")
        badge(
            im,
            490,
            854,
            890,
            "조화평균  53.3     <     산술평균  60",
            PAPER,
            D,
            47,
            140,
        )
        return
    if k == 4:
        for i, (label, ref) in enumerate([("조화평균  ↑", "hm"), ("FID  ↓", "fid")]):
            y = 127 + i * 445
            txt(im, 45, y, label, 48, INK, "b", "l")
            vals = BENCH["style"][ref]
            for j, v in enumerate(vals):
                yy = y + 107 + j * 98
                txt(
                    im,
                    47,
                    yy,
                    ["피드백 미사용", "피드백 사용"][j],
                    33,
                    M,
                    "b",
                    "l",
                    195,
                )
                box(im, 265, yy - 22, 445, 44, "#DFE6E6")
                box(
                    im,
                    265,
                    yy - 22,
                    445 * v / 100 * (ease(2 * u) if j else 1),
                    44,
                    (HOT if i else TEAL) if j else M,
                )
                txt(im, 943, yy, f"{v:.{2 if i else 1}f}", 56, INK, "mb", "r")
        line(im, (43, 465), (936, 465), L)
        return
    if k == 3:
        rows = [("물체 이름", "name", TEAL), ("짧은 묘사", "short", HOT)]
        title = "물체 억제 점수    /    표현별"
    else:
        rows = [
            ("피드백 없이 탐색", "no_feedback", M),
            ("피드백을 반영", "feedback", TEAL),
        ]
        if k == 2:
            rows.append(("MACE", "MACE", BLUE))
        title = "물체 전체    /    조화평균"
    txt(im, 490, 72, title, 49)
    for i in range(5):
        x = 66 + i * 212
        line(im, (x, 174), (x, 927), L, 2)
        txt(im, x, 164, i * 25, 32, M, "mb")
    for i, (label, key, c) in enumerate(rows):
        y = 298 + i * (258 if len(rows) == 3 else 358)
        val = obj[key]
        txt(im, 67, y, label, 44, INK, "b", "l")
        txt(im, 915, y, f"{val:.1f}", 65, c, "en", "r")
        box(im, 66, y + 69, 848, 65, "#E0E6E6")
        box(
            im,
            66,
            y + 69,
            848 * val / 100 * (ease(u * 1.8) if i == len(rows) - 1 else 1),
            65,
            c,
        )


def closing(im, k, u):
    if k == 0:
        road(im, 1)
        txt(im, 490, 70, "한 번의 성공", 48)
        model(im, 490, 492, 854, az=12 + 16 * u, alpha=0.1 + 0.9 * u)
        badge(im, 490, 905, 750, "직접 이름을 말했을 때만?", HOT, WARM, 42, 93)
        return
    for i, (kind, st, st2, c) in enumerate(
        [
            ("bike", "처음 보는 묘사", "목표 억제", HOT),
            ("moto", "남겨야 할 물체", "능력 보존", TEAL),
        ]
    ):
        y = 175 + 375 * i
        model(im, 257, y, 514, kind, az=(11 + 9 * u) if k == 2 else None)
        txt(im, 559, y - 44, st, 40, M, "b", "l")
        txt(im, 559, y + 43, st2, 56, c, "b", "l")
        track(
            im,
            (42, y + 181),
            (939, y + 181),
            ease(u * 2 - 0.45 * i) if k == 1 else 1,
            c,
            4,
            7,
        )
    badge(
        im,
        490,
        865,
        918,
        [
            "",
            "같은 초기 잡음    /    편집 전후 비교",
            "장면 품질도 별도로 확인",
            "다른 표현에서도 같은 결과인가?",
        ][k],
        PAPER,
        D,
        45,
        119,
    )


def scene(s, k, u):
    im = Image.new("RGB", (980, 989), BG)
    if s in (4, 5, 6):
        plot(im, k, s, u)
    else:
        {
            0: opening,
            1: pipeline,
            2: attention,
            3: patches,
            7: search,
            8: scores,
            9: closing,
        }[s](im, k, u)
    return im
