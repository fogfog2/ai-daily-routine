"""Produce the WSP handout, replay data and sprites from the recorded experiment."""

from zipfile import ZIP_DEFLATED, ZipFile

from film import line, roundbox, txt
from graphics import (
    DATA,
    FULL,
    HERE,
    MEAS,
    OUT,
    TOUCH,
    WORK,
    D,
    answer,
    paste,
    photo,
    view,
)
from graphics import (
    RED as TAGGED,
)
from PIL import Image
from reportlab import rl_config
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

PAPER_URL = "https://rikiyat.github.io/blog/weight-space-programming/"
SITE = "https://fogfog2.github.io/ai-concepts/docs/wsp-lab.html#experiment"
INK = "#102236"
TEAL = "#00695d"
MUTE = "#485f71"
RED = "#b84221"
BLUE = "#005585"
PAPER = "#f7f8f6"
GRID = "#c4d2d6"


def label(p, x, y, s, sz=50, c=INK, w=1250):
    txt(p, x, y, s, sz, c, "b", "l", w)


def page(k, title, footer):
    p = Image.new("RGB", (3000, 1750), PAPER)
    label(
        p,
        114,
        105,
        "AI CONCEPTS     /     WSP      +      LAB",
        45,
        TEAL,
    )
    txt(p, 2878, 105, f"2027.01.01     /     0{k}", 45, MUTE, "mb", "r")
    line(p, (115, 168), (2880, 168), INK, 4)
    label(p, 112, 285, title, 93, INK, 2770)
    line(p, (115, 1568), (2880, 1568), GRID, 3)
    label(p, 116, 1650, footer, 42, MUTE, 2700)
    return p


NOTES = [
    [
        "입력은 840 × 720 픽셀 합성 팩이다. 각 픽셀의 빨강 값이 82 이상이며 초록의 1.5배 이상, 파랑의 1.4배 이상이면 남긴다.",
        "대각선을 포함해 서로 이어진 픽셀 600개 이상을 한 덩어리로 센다. 위에서 190픽셀까지는 가격표가 붙는 구역이다.",
        "왼쪽과 오른쪽은 같은 배치다. 파란 가격표는 색 조건에 걸리지 않으므로 원래 검사기도 수량을 맞힌다.",
    ],
    [
        "WSP 원 연구에서는 언어 모델이 가중치를 읽고 고치는 코드를 작성했다. 여기서는 두 입력을 받는 마지막 한 층을 사람이 직접 고쳤다.",
        "두 팩 모두 원래 출력은 6이다. 편향만 바꾸면 두 값이 함께 움직인다. 위쪽에서 센 개수에 곱하는 가중치를 0에서 −1로 바꾸면 구분할 수 있다.",
        "이 계산에서는 원래 출력에서 위쪽 개수를 빼는 후처리와 직접 편집이 똑같이 작동한다. 더 복잡한 신경망에도 성립한다는 뜻은 아니다.",
    ],
    [
        "보통 팩은 4·5·6알과 가격표 없음·파랑·빨강을 두 배치로 그린 18장이다. 겹침 팩은 6알만 같은 가격표와 두 배치로 조합한 6장이다.",
        "겹침 팩 중 빨간 가격표가 있는 2장은 원래 검사기가 개수를 맞힌다. 토마토에서 빠진 하나와 가격표에서 더한 하나가 우연히 상쇄됐다.",
        "한 알씩 분리하는 과정과 가격표 구역이 고정된다는 조건을 따로 확인해야 한다. 실제 매장에서의 정확도나 언어 모델의 편집 성공률은 측정하지 않았다.",
    ],
]


def draw():
    p = page(
        1,
        "다섯 알인데 여섯 알로 보인 이유",
        "직접 생성한 합성 입력   /   같은 배치의 5알 팩 2장   /   가운데는 왼쪽 입력에서 추출한 빨간 영역",
    )
    for j, (name, mask, title) in enumerate(
        [
            (TAGGED, False, "빨간 가격표"),
            (TAGGED, True, "검사기가 센 영역"),
            ("A-5-blue", False, "파란 가격표로 교체"),
        ]
    ):
        x = 570 + j * 930
        txt(p, x, 495, title, 61, TEAL)
        paste(p, view(name, mask), x, 960)
        if mask:
            roundbox(p, x - 418, 603, 835, 185, 30, None, "#ffdd7a", 8)
        r, b = DATA[name]["x"]
        txt(p, x, 1435, f"전체 {r}개   ·   위쪽 {b}개", 60, RED if b else TEAL)
    p.save(OUT / "figure-1.png")
    p = page(
        2,
        "전체 개수에서 무엇을 뺄까?",
        "합성 입력 2장   /   R은 전체, P는 위쪽 띠의 빨간 덩어리 수   /   원래 가중치 [1, 0], 편집 후 [1, −1]   /   단위는 알",
    )
    xs = [395, 978, 1462, 2040, 2636]
    for x, title in zip(
        xs, ["포장", "정답", "원본   R", "편향   R − 1", "편집   R − P"]
    ):
        txt(p, x, 488, title, 54, MUTE)
    for j, name in enumerate([TAGGED, FULL]):
        y = 815 + 485 * j
        line(p, (115, y - 247), (2876, y - 247), GRID, 3)
        paste(p, photo(name, False, 410), xs[0], y)
        truth = DATA[name]["truth"]
        txt(p, xs[1], y, truth, 94, INK)
        for x, method in zip(xs[2:], ["base", "bias", "patch"]):
            a = answer(name, method)
            r, b = DATA[name]["x"]
            eq = {
                "base": str(a),
                "bias": f"{r} − 1 = {a}",
                "patch": f"{r} − {b} = {a}",
            }[method]
            col = TEAL if a == truth else RED
            txt(p, x, y - 35, eq, 76, col)
            txt(p, x, y + 84, "정답" if a == truth else "오답", 41, col)
    p.save(OUT / "figure-2.png")
    p = page(
        3,
        "두 알이 붙으면 가중치를 고쳐도 놓친다",
        "합성 팩 총 24장   /   맞힌 장수 ÷ 조건별 전체 장수   /   오른쪽은 가격표가 빨간 6알 팩의 겹친 부분",
    )
    for x, title in zip(
        [406, 1026, 1570, 2400],
        ["계산 방식", "보통 팩", "겹침 팩", "두 알이 한 덩어리로"],
    ):
        txt(p, x, 486, title, 56, MUTE)
    for j, (name, method) in enumerate(
        zip(["원본", "항상 1 빼기", "가중치 편집", "출력에서 P 빼기"], D)
    ):
        y = 696 + 233 * j
        line(p, (115, y - 112), (1810, y - 112), GRID, 3)
        txt(p, 406, y, name, 57, INK)
        for x, key, n in [(1026, "hits", 18), (1570, "stress", 6)]:
            txt(
                p, x, y, f"{D[method][key]} / {n}", 72, RED if key == "stress" else TEAL
            )
    for j, mask in enumerate([False, True]):
        paste(
            p,
            view(TOUCH, mask).crop((304, 429, 682, 690)).resize((605, 418)),
            2400,
            804 + 473 * j,
        )
    p.save(OUT / "figure-3.png")


def sprites():
    for mask, file in [(False, "packs.webp"), (True, "masks.png")]:
        atlas = Image.new("RGB", (4 * 448, 6 * 384))
        for j, row in enumerate(MEAS):
            atlas.paste(photo(row["id"], mask, 448), (448 * (j % 4), 384 * (j // 4)))
        atlas.save(OUT / file, quality=92, method=5, optimize=True)


def notes():
    rl_config.useA85 = False
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    c = Canvas(str(OUT / "wsp-lab.pdf"), pagesize=(842, 595))
    c.setTitle("WSP 검증 실험 · 방울토마토와 가격표")
    c.setAuthor("AI Concepts")
    for i, paragraph in enumerate(NOTES, 1):
        c.drawImage(str(OUT / f"figure-{i}.png"), 25, 124, 792, 462)
        c.setFont("KR", 11)
        c.setFillColorRGB(0.06, 0.14, 0.23)
        for j, s in enumerate(paragraph):
            assert pdfmetrics.stringWidth(s, "KR", 11) < 785
            c.drawString(52, 100 - 21 * j, s)
        c.setFont("KR", 10)
        c.setFillColorRGB(0.01, 0.42, 0.37)
        for j, (s, url) in enumerate([("원 보고", PAPER_URL), ("웹 실험", SITE)]):
            x = 52 + 132 * j
            c.drawString(x, 33, s)
            c.linkURL(url, (x, 28, x + 108, 50))
        c.showPage()
    c.save()


if __name__ == "__main__":
    draw()
    notes()
    sprites()
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for name in ("experiment.py", "scenes.py"):
            z.write(HERE / name, name)
        z.write(HERE / "experiment.md", "README.md")
        for name in ("values.json", "measurements.json"):
            z.write(WORK / name, name)
        for name in [TAGGED, FULL, TOUCH]:
            for folder in ("inputs", "masks"):
                file = f"{folder}/{name}.png"
                z.write(WORK / file, file)
