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


EXTRA = []
NOTES = [
    [
        "정답이 배인 그림에 대해 기준 모델의 답을 사과로 정했다. 첫 사례에서는 동료 셋이 배, 두 번째에서는 배·감·자두라고 답한다.",
        "두 사례에서 모두 기준과 일치하는 동료가 없다. 동료끼리만 비교하면 세 쌍이 모두 일치하거나 한 쌍도 일치하지 않는다.",
    ],
    [
        "단어가 완전히 같은지 비교하면 한 단어 답의 토큰 F1과 같다. 동료끼리의 일치율에서 기준과의 일치율을 빼면 고립도가 나온다.",
        "고립도는 오답일 확률이 아니다. 다른 모델이 같은 이유로 오류를 낸다면, 기준 모델만 정답일 수도 있다.",
    ],
    [
        "가상의 여섯 사례다. 0은 정답을 보장하지 않고 1도 오답을 보장하지 않는다. 위험 추정에는 답변을 생성할 때의 확률 등도 쓴다.",
        "논문 표 3에서 네 조건의 평균 AURC는 합의 엔트로피 0.2234, SPAR 0.2076이었다. 낮을수록 좋은 지표다.",
    ],
]


def diagram(p, cx, cy, row):
    pts = [(cx, cy), (cx, cy - 322), (cx - 368, cy + 244), (cx + 368, cy + 244)]
    for a in range(4):
        for b in range(a):
            s = row["edges"][a][b]
            line(p, pts[a], pts[b], TEAL if s else GRID, 15 if s else 5)
    for j, (x, y) in enumerate(pts):
        circle(p, x, y, 113, INK if not j else PAPER, TEAL if j else INK, 5)
        txt(
            p, x, y - 44, "기준" if not j else f"동료 {j}", 32, PAPER if not j else MUTE
        )
        txt(p, x, y + 31, row["answers"][j], 58, PAPER if not j else INK)


def draw():
    p = page(
        1,
        "셋이 모두 반대해도 서로 동의한다는 뜻은 아니다",
        "한 장의 배 그림   /   가상 답변 4개   /   초록색은 같은 답, 회색은 다른 답을 연결한다. 가운데가 기준이다.",
    )
    show(p, 408, 865, 536)
    label(p, 208, 1273, "정답은 배", 74, TEAL)
    for i, x in enumerate((1280, 2375)):
        diagram(p, x, 925, CASES[i])
        txt(p, x, 1422, ["동료끼리 3쌍 일치", "동료끼리 0쌍 일치"][i], 56, TEAL)
    p.save(OUT / "figure-1.png")
    p = page(
        2,
        "답변 관계를 두 번 센다",
        "SPAR 논문 식 (1)과 (2)   /   각각 세 쌍을 비교한다. 고립도의 범위는 −1에서 1이다.",
    )
    for j, (name, detail) in enumerate(
        [
            ("기준과의 일치율", "세 동료가 기준과 몇 번 일치할까?"),
            ("동료끼리의 일치율", "세 동료끼리 맺는 세 쌍 중 몇 쌍이 같을까?"),
            ("고립도", "동료끼리의 일치율에서 기준과의 일치율을 뺀 값"),
        ]
    ):
        y = 567 + j * 350
        label(p, 123, y, name, 64, INK)
        label(p, 123, y + 102, detail, 47, MUTE, 1345)
        for x, r in zip([1888, 2545], CASES[:2]):
            value = [f"{r['focal']} / 3", f"{r['peer']} / 3", str(int(r["I"]))][j]
            txt(p, x, y + 54, value, 90, TEAL if j == 2 else INK, "mb")
        line(p, (120, y + 201), (2875, y + 201), GRID, 3)
    for x, s in zip([1888, 2545], ["셋 다 배", "서로 다른 답"]):
        txt(p, x, 452, s, 48, TEAL)
    p.save(OUT / "figure-2.png")
    p = page(
        3,
        "혼자 다른 답을 한 모델이 맞을 수도 있다",
        "직접 구성한 6가지 응답   /   한 단어씩 비교   /   소수 둘째 자리로 반올림   /   정답은 배",
    )
    xs = [290, 997, 1710, 2224, 2689]
    for x, s in zip(xs, ["기준", "동료 세 답", "동료 일치율", "고립도", "기준 정오"]):
        txt(p, x, 480, s, 54, MUTE)
    for i, r in enumerate(CASES):
        y = 649 + 151 * i
        line(p, (117, y - 73), (2876, y - 73), GRID, 3)
        for j, (x, s) in enumerate(
            zip(
                xs,
                [
                    r["answers"][0],
                    " · ".join(r["answers"][1:]),
                    f"{r['peer']} / 3",
                    f"{r['I']:.2f}",
                    "정답" if r["correct"] else "오답",
                ],
            )
        ):
            txt(p, x, y, s, 57, INK if j < 4 else TEAL if r["correct"] else RED)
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
