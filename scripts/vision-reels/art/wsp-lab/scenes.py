"""Orthographic drilled plate and measurements driven by experiment.py."""

from math import cos, pi, sin

from graphics import (
    BG,
    DATA,
    GOLD,
    HOT,
    INK,
    OUT,
    TEAL,
    D,
    Image,
    L,
    M,
    box,
    circle,
    ease,
    line,
    lru_cache,
    txt,
)
from PIL import ImageDraw

NOTES = [
    [
        "두 입력으로 판정하는 가상의 검사 모델",
        "금속판 60 × 40 × 6 mm   /   구멍 지름 10 mm",
        "불량 조건    편차 ≥ 1 mm",
        "위치 센서가 정확하다고 가정",
    ],
    [
        "편차는 mm 단위의 수치로 입력",
        "밝기 지수    어두움 −1  ·  보통 0  ·  밝음 +1",
        "점수 ≥ 1일 때 불량 판정",
    ],
    [
        "편집자와 검사 모델은 별개",
        "직접 설계한 두 후보   /   자동 탐색 아님",
        "한 번에 한 가지 값만 변경",
        "밝은 조건 1건으로는 구분 불가",
    ],
    [
        "칸 하나는 한 조건    /    총 18개",
        "거부한 정상 1건   ·   놓친 불량 2건",
        "기준을 높이면 어두울 때 더 많이 놓친다",
    ],
    [
        "동일한 6개 위치 × 3개 조명",
        "센서가 실제 편차를 그대로 전달",
        "후처리도 같은 결과   /   단일 선형 모델",
    ],
    [
        "위치 센서에만 오차를 추가",
        "조명 세 가지에서 같은 위치를 반복",
        "입력 오류와 가중치 문제를 분리",
    ],
    [
        "실패와 보존 조건을 한 쌍으로",
        "같은 입력과 같은 비용 기준",
        "평가용 표본은 편집기에 공개하지 않기",
        "새 조건에서 검증한 뒤 채택",
    ],
]


def plate(im, x, y, scale, angle, brightness, offset):
    """Project 3D vertices. Clip the visible inner cylinder to its top rim."""
    c, s = cos(angle), sin(angle)

    def p(a, b, h=0):
        return (
            x + scale * (a * c - b * s),
            y + scale * ((a * s + b * c) * 0.61 - h * 0.7924),
        )

    def ring(h=0, r=5):
        return [
            p(offset + r * cos(i * pi / 80), r * sin(i * pi / 80), h)
            for i in range(160)
        ]

    draw = ImageDraw.Draw(im)
    for j in range(-4, 5):
        for a, b in [((j * 10, -40), (j * 10, 40)), ((-40, j * 10), (40, j * 10))]:
            line(im, p(*a, -8), p(*b, -8), "#132839", 2)
    corners = [(-30, -20), (30, -20), (30, 20), (-30, 20)]
    bottom = [p(a, b, -6) for a, b in corners]
    top = [p(a, b) for a, b in corners]
    draw.polygon([p(a, b, -7) for a, b in corners], fill="#050910")
    for i, color in [(1, "#3A5368"), (2, "#637F96")]:
        draw.polygon(
            [top[i], top[i + 1], bottom[i + 1], bottom[i]],
            fill=color,
            outline="#93AFC1",
            width=2,
        )
        for k in range(1, 6):
            line(im, p(*corners[i], -k), p(*corners[i + 1], -k), "#4A637B", 1)
    mask = Image.new("L", im.size)
    m = ImageDraw.Draw(mask)
    m.polygon(top, 255)
    m.polygon(ring(), 0)
    surf = Image.new("RGB", im.size)
    for j in range(-120, 121):
        v = j / 6
        a = int(
            156 + brightness * 21 + 24 * cos(v * 0.22 + angle * 4) + 4 * sin(j * 4.89)
        )
        line(surf, p(-31, v), p(31, v), (a - 18, a + 6, a + 24), int(scale * 0.22) + 2)
    im.paste(surf, mask=mask)
    draw.line(top + [top[0]], fill="#DCFAFF", width=3)
    opening = Image.new("L", im.size)
    ImageDraw.Draw(opening).polygon(ring(), 255)
    wall = Image.new("RGB", im.size, "#07121F")
    wd = ImageDraw.Draw(wall)
    upper, lower = ring(), ring(-6)
    for i in range(160):
        theta = (i - 0.5) * pi / 80 + angle
        if sin(theta) < 0:
            g = round(64 + 27 * cos(theta * 3))
            wd.polygon(
                [upper[i - 1], upper[i], lower[i], lower[i - 1]], (g - 22, g, g + 16)
            )
    im.paste(wall, mask=opening)
    draw.line(upper + [upper[0]], fill="#EDF9FF", width=4)
    for a, b in [((-12, 0), (12, 0)), ((0, -12), (0, 12))]:
        line(im, p(*a), p(*b), "#063B47", 4)
    circle(im, *p(offset, 0), scale * 0.45, TEAL, "#0B2139", 2)
    return p(offset, 0)


def lattice(im, data, show):
    txt(im, 490, 218, "구멍 중심의 편차  (mm)", 37, M)
    for j, row in enumerate(data["rows"][:6]):
        txt(im, 210 + j * 132, 307, f"{row['offset']:.1f}", 40, INK, "mb")
    for i, l in enumerate(["밝음", "보통", "어두움"]):
        txt(im, 15, 415 + i * 140, l, 39, M, "b", "l")
    for n, r in enumerate(data["rows"]):
        x, y = 210 + 132 * (n % 6), 415 + 140 * (n // 6)
        error = r["error"]
        color = {"ok": TEAL, "fp": GOLD, "fn": HOT}[error]
        box(im, x - 57, y - 57, 114, 114, L)
        if n < show * 18:
            if error == "ok":
                circle(im, x, y, 21, None, color, 6)
            else:
                box(im, x - 57, y - 57, 114, 114, color)
                txt(im, x, y, "거부" if error == "fp" else "누락", 36, BG)
    txt(
        im,
        490,
        850,
        f"정상 거부   {data['fp']}건       불량 누락   {data['fn']}건",
        46,
        INK,
    )
    txt(im, 490, 935, "○  올바른 판정", 34, TEAL)


@lru_cache(8)
def diagram(s, k):
    im = Image.new("RGB", (980, 990), BG)
    if s == 1:
        a = DATA["base"]["rows"][2]
        for x, label, v, color in [
            (235, "위치 입력", a["reading"], TEAL),
            (745, "밝기 기여", DATA["base"]["weight"] * a["light"], GOLD),
        ]:
            box(im, x - 191, 90, 382, 254, D)
            txt(im, x, 167, label, 44, INK)
            txt(im, x, 258, f"{v:.1f}", 80, color, "mb")
            line(im, (x, 344), (490, 505), M, 4)
        circle(im, 490, 505, 50, L)
        txt(im, 490, 504, "+", 66, INK)
        txt(im, 490, 682, f"점수   {a['score']:.1f}", 68, HOT if k == 2 else INK)
        txt(
            im,
            490,
            927,
            "정상 부품을 불량으로 판정" if k == 2 else "기준 1.0 이상이면 불량",
            45,
            HOT if k == 2 else M,
        )
    if s == 2:
        txt(im, 490, 102, "목표와 가중치   →   편집자   →   후보", 48, TEAL)
        for j, (key, title) in enumerate(
            [
                ("base", "원본"),
                ("threshold", "A   기준 변경"),
                ("patch", "B   가중치 편집"),
            ]
        ):
            y = 298 + j * 240
            d = DATA[key]
            r = d["rows"][2]
            box(im, 20, y - 99, 940, 202, D)
            txt(im, 64, y - 40, title, 44, INK, "b", "l")
            txt(
                im,
                64,
                y + 45,
                f"밝기 계수  {d['weight']:.1f}     기준  {d['threshold']:.1f}",
                38,
                M,
                "r",
                "l",
            )
            if k >= 2 or not j:
                txt(
                    im,
                    895,
                    y,
                    f"{r['score']:.1f}   " + ("거부" if r["reject"] else "통과"),
                    48,
                    HOT if r["reject"] else TEAL,
                    "b",
                    "r",
                )
    if s == 6:
        for j, (label, body) in enumerate(
            [
                ("목표와 보존", "정상 거부를 줄이고 불량 누락은 늘리지 마."),
                ("비교 대상", "원본과 밝기 보정도 같은 입력으로 평가해."),
                ("중단 기준", "새 조명에서 누락이 늘면 원본으로 복구해."),
                ("결과 기록", "수정값과 조건별 오판 건수를 표로 남겨."),
            ]
        ):
            y = 146 + j * 230
            box(im, 10, y - 94, 960, 188, D)
            txt(
                im,
                53,
                y - 39,
                f"0{j + 1}    " + label,
                42,
                TEAL if j <= k else M,
                "b",
                "l",
            )
            txt(im, 53, y + 40, body, 40, INK if j <= k else M, "r", "l", 883)
    return im


def scene(s, k, u, t):
    im = diagram(s, k).copy()
    if s == 0:
        center = plate(
            im, 490, 432, 12.9, 0.57 - 0.32 * ease(t / 15), sin(t * 1.4), 0.8
        )
        if k >= 2:
            line(im, center, (696, 164), TEAL, 4)
            txt(im, 696, 120, "중심 편차", 38, TEAL)
        txt(
            im,
            490,
            876,
            [
                "조명 변화   /   부품 고정",
                "가상 검사대   ·   정사영",
                "1 mm 이상   →   불량",
                "0.8 mm   →   정상",
            ][k],
            58,
            TEAL,
        )
    elif s == 1:
        box(im, 70, 792, 840, 17, L)
        box(
            im,
            70,
            792,
            840 * DATA["base"]["rows"][2]["score"] / 1.6,
            17,
            TEAL if k < 2 else HOT,
        )
        line(im, (595, 759), (595, 843), INK, 6)
    elif s in (2, 6):
        y = (298 + 240 * max(0, k - 1)) if s == 2 else 146 + 230 * k
        box(im, 10, y - 90, 7, 179 * ease(u * 3), TEAL)
    else:
        mode = (
            "base"
            if s == 3 and k < 2
            else "threshold"
            if s == 3
            else "patch"
            if s == 4
            else "drift"
        )
        title = {
            "base": "원본   /   기준 1.0",
            "threshold": "A   /   기준 1.4",
            "patch": "B   /   밝기 계수 0",
            "drift": "B   /   센서 오차 −0.2 mm",
        }[mode]
        txt(im, 490, 98, title, 52, TEAL if s != 5 else GOLD)
        if s == 5 and k == 0:
            row = DATA["drift"]["rows"][3]
            txt(im, 490, 304, f"실제 편차    {row['offset']:.1f} mm", 59, INK)
            txt(im, 490, 450, "↓    −0.2 mm", 48, GOLD)
            txt(im, 490, 607, f"센서 입력    {row['reading']:.1f} mm", 59, TEAL)
            txt(im, 490, 844, "기준 1.0 mm   /   세 조명의 판정은?", 42, M)
            return im
        lattice(im, DATA[mode], 1)
        if s == 5 and k or s == 4 and k == 1:
            box(im, 549, 342, 114, 428, None, GOLD, 5)
    return im


def poster():
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 70, 134, "AI CONCEPTS    /    WSP", 43, TEAL, "mb", "l")
    txt(im, 70, 290, "같은 부품인데", 94, INK, "b", "l")
    txt(im, 70, 422, "왜 불량이 됐을까?", 94, INK, "b", "l")
    layer = Image.new("RGB", (1080, 850), BG)
    plate(layer, 540, 400, 14, 0.44, 0.8, 0.8)
    im.paste(layer, (0, 566))
    line(im, (70, 1480), (1010, 1480), L, 4)
    txt(im, 70, 1590, "가중치 하나를 고친 뒤", 72, TEAL, "b", "l")
    txt(im, 70, 1700, "18가지 조건으로 검증하기", 72, INK, "b", "l")
    im.save(OUT / "overview.preview.jpg", quality=95, subsampling=0)
