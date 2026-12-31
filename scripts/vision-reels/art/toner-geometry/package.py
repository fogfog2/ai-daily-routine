"""Print plates and replay bundle for the AI Daily video."""

from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from film import OUT, HERE, WORK, D, DATA, CASES, txt, line, circle, box, roundbox, show
import json

META = json.loads((HERE / "lesson.json").read_text("utf8"))

PAPER_URL = "https://arxiv.org/html/" + META["arxiv"] + "v1"
SITE = "https://fogfog2.github.io/ai-concepts/docs/" + META["slug"] + ".html#experiment"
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
        f"AI DAILY     /     {META['n']}      +      {META['name'].split()[0].upper()}",
        45,
        TEAL,
    )
    txt(p, 2878, 105, f"{META['day']}     /     0{k}", 45, MUTE, "mb", "r")
    line(p, (115, 168), (2880, 168), INK, 4)
    label(p, 112, 285, title, 93, INK, 2770)
    line(p, (115, 1568), (2880, 1568), GRID, 3)
    label(p, 116, 1650, footer, 42, MUTE, 2700)
    return p


def tile(p, x, y, src, size):
    p.paste(src.resize(size, Image.Resampling.LANCZOS), (x, y))


EXTRA = ["compare_reference.py", "reference-results.json"]
NOTES = [
    [
        "색과 모양은 실제 사진의 픽셀에서 측정한 값이 아니라 비교를 위해 지정한 두 좌표다. 색의 부호와 모양 값은 고정했다.",
        "각 점의 색 좌표를 제곱해 평균을 내면 1에서 16으로 바뀐다. 모양은 계속 1이다. 이 네 점에서 두 좌표의 곱을 평균하면 0이다.",
    ],
    [
        "입력 2차 모멘트의 고유값을 그 평균으로 나누고 0.001을 더한다. 보정에는 이 값의 −0.5제곱과 −0.125제곱을 쓴다.",
        "첫 단계에서 색과 모양의 비는 약 1로 줄어든다. 직교화와 두 번째 보정을 거쳐 입력에 적용한 최종 출력의 비는 이 값과 다르다.",
    ],
    [
        "색과 모양의 목표는 모두 첫 번째 사과에서 +1이다. 평균 제곱 오차는 사과 4개 × 두 출력의 제곱 오차 합을 8로 나눈 값이다.",
        "한 번 업데이트한 이 예제는 장기 학습의 우열을 보여 주지 않는다. 8개 조건 모두 저자 코드와 가중치 차이가 0.000001 미만이었다.",
    ],
]


def draw():
    p = page(
        1,
        "같은 사과를 다른 단위로 표현하면",
        "사과 4개   /   가로는 붉은 정도, 세로는 둥근 정도   /   입력 점수는 비교를 위해 직접 지정한 상대값이다.",
    )
    for j, k in enumerate([0, 4]):
        cx = 782 + 1429 * j
        txt(p, cx, 486, ["색 점수 그대로", "색 점수 4배"][j], 59, TEAL)
        for a in range(-4, 5):
            line(p, (cx + a * 138, 626), (cx + a * 138, 1389), GRID, 3)
            txt(p, cx + a * 138, 1442, str(a), 38, MUTE)
        for v in (-1, 0, 1):
            line(
                p,
                (cx - 619, 1000 - v * 138),
                (cx + 616, 1000 - v * 138),
                INK if v == 0 else GRID,
                4,
            )
        line(p, (cx, 606), (cx, 1390), INK, 5)
        txt(p, cx, 560, "모양", 38, MUTE)
        for a, b in CASES[k]["x"]:
            show(p, cx + a * 138, 1000 - b * 138, 210, False, a > 0, b < 0)
    p.save(OUT / "figure-1.png")
    p = page(
        2,
        "입력의 차이를 읽고 학습 방향을 두 번 보정한다",
        "색 점수 4배   /   입력 2차 모멘트의 대각 원소는 16과 1   /   저자 구현의 기본 지수와 안정화 항 사용",
    )
    r = CASES[5]
    for j, (a, b, c) in enumerate(
        [
            ("입력 통계", "제곱 평균 16과 1", "색 방향의 크기가 더 크다."),
            ("직교화 전", "보정 지수 0.5", "큰 방향을 강하게 줄인다."),
            ("직교화 후", "보정 지수 0.125", "두 방향의 비중을 다시 조절한다."),
        ]
    ):
        x = 115 + j * 939
        roundbox(p, x, 480, 866, 530, 28, "#e1eeeb")
        label(p, x + 55, 579, f"0{j + 1}   {a}", 53, TEAL, 765)
        label(p, x + 55, 745, b, 65, INK, 762)
        label(p, x + 55, 903, c, 42, MUTE, 765)
    label(p, 117, 1158, "직교화에 들어가기 전의 두 방향 크기 비", 51, MUTE, 1950)
    label(
        p,
        117,
        1337,
        f"처음   {r['before']:.3f}       →       첫 보정 직후   {r['inside']:.3f}",
        86,
        TEAL,
        2680,
    )
    p.save(OUT / "figure-2.png")
    p = page(
        3,
        "출력의 비율과 정답까지의 거리는 다르다",
        "색 점수 4배   /   가중치 2×2   /   학습률 0.1   /   한 번 업데이트한 직후   /   오른쪽 오차는 사과 4개 전체 기준",
    )
    for j, c in enumerate([CASES[4], CASES[5]]):
        y = 674 + 329 * j
        line(p, (116, y - 131), (2879, y - 131), GRID, 3)
        for x, title, s in zip(
            [347, 1032, 1812, 2527],
            ["입력 보정", "첫 사과의 출력", "색 ÷ 모양", "평균 제곱 오차"],
            [
                "끔" if j == 0 else "켬",
                f"({c['prediction'][0][0]:.4f}, {c['prediction'][0][1]:.4f})",
                f"{c['response']:.2f}배",
                f"{c['loss']:.3f}",
            ],
        ):
            if not j:
                txt(p, x, 458, title, 53, MUTE)
            txt(p, x, y, s, 75, TEAL if j else INK)
    roundbox(p, 114, 1230, 2762, 209, 24, "#e3eeeb")
    label(
        p,
        176,
        1336,
        "비율은 1에 가까워졌지만 두 출력 모두 작아져, 목표 (1, 1)에서 더 멀어졌다.",
        58,
        INK,
        2580,
    )
    p.save(OUT / "figure-3.png")


def notes():
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    c = Canvas(str(OUT / "notes.pdf"), pagesize=(842, 595))
    c.setTitle(f"AI Daily {META['n']} · {META['name']}")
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
        for j, (s, url) in enumerate([("원 논문", PAPER_URL), ("웹 실험", SITE)]):
            x = 52 + 132 * j
            c.drawString(x, 33, s)
            c.linkURL(url, (x, 28, x + 108, 50))
        c.showPage()
    c.save()


def pack():
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for name in ["experiment.py", "protocol.md", "README.md", *EXTRA]:
            z.write(HERE / name, name)
        for name in ["results.json", "measures.npz"]:
            z.write(WORK / name, name)


if __name__ == "__main__":
    draw()
    notes()
    pack()
