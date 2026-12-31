"""Print plates and replay bundle for the same one-dimensional depth experiment."""

from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from film import (
    OUT,
    HERE,
    WORK,
    D,
    DATA,
    T,
    A,
    BLUR,
    CASES,
    BASE,
    txt,
    line,
    circle,
    box,
    model,
    roundbox,
    iso,
)

PAPER_URL = "https://arxiv.org/html/2612.47022v1"
SITE = "https://fogfog2.github.io/ai-concepts/docs/snapback-depth.html#experiment"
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
    label(p, 114, 105, "AI DAILY     /     79      +      SNAPBACK", 45, TEAL)
    txt(p, 2878, 105, f"2026.12.29     /     0{k}", 45, MUTE, "mb", "r")
    line(p, (115, 168), (2880, 168), INK, 4)
    label(p, 112, 285, title, 93, INK, 2770)
    line(p, (115, 1568), (2880, 1568), GRID, 3)
    label(p, 116, 1650, footer, 42, MUTE, 2700)
    return p


def tile(p, x, y, src, size):
    p.paste(src.resize(size, Image.Resampling.LANCZOS), (x, y))


def draw():
    p = page(
        1,
        "두 거리가 섞이면 점이 허공에 뜬다",
        "합성 단면 한 줄   /   가로 8칸   /   직교 투영   /   거리는 cm 단위   /   점선은 실제 표면과의 차이",
    )
    for j, yaw in enumerate([0, 1.125]):
        q = BASE.copy()
        model(q, yaw, 5.3, BLUR, True, j == 0)
        tile(p, 112 + 1040 * j, 410, q.crop((0, 425, 1080, 1400)), (1000, 903))
    label(p, 116, 1411, "정면에서 본 오렌지와 벽", 56)
    label(p, 1156, 1411, "옆에서 본 같은 여덟 칸", 56)
    for j, (name, val, c) in enumerate(
        [
            ("오렌지 단면", "40 cm", RED),
            ("4번 칸의 추정값", f"{BLUR[3]:g} cm", TEAL),
            ("배경 벽", "80 cm", BLUE),
        ]
    ):
        y = 507 + j * 347
        label(p, 2250, y, name, 52, MUTE, 590)
        label(p, 2250, y + 135, val, 104, c, 630)
        line(p, (2250, y + 260), (2870, y + 260), GRID, 4)
    p.save(OUT / "figure-1.png")
    p = page(
        2,
        "사진 속 윤곽을 따라 깊이를 고치는 방법",
        "Donghun Ryu 외, SnapBack   /   arXiv 2612.47022v1 제3절   /   합성 입력으로 그린 원리도",
    )
    for j, (name, note) in enumerate(
        [
            ("사진", "색과 모양에서 경계를 찾는다."),
            ("기본 깊이 지도", "경계 주변에 두 깊이가 섞여 있다."),
            ("보정한 깊이의 예", "윤곽을 따라 앞뒤 면이 나뉜다."),
        ]
    ):
        q = BASE.copy()
        iso(q, j, 540, 895, 1.01)
        x = 115 + 938 * j
        tile(p, x, 410, q.crop((0, 545, 1080, 1245)), (888, 576))
        label(p, x, 1080, name, 61, TEAL, 888)
        label(p, x, 1187, note, 44, INK, 880)
    roundbox(p, 115, 1320, 2766, 165, 25, "#e0eeeb")
    label(
        p,
        185,
        1400,
        "기본 모델 고정     →     별도 보정망 학습     →     주변 값의 비중과 위치 선택     →     경계 밖은 원래 깊이 유지",
        51,
        TEAL,
        2630,
    )
    p.save(OUT / "figure-2.png")
    p = page(
        3,
        "표면에 다 붙어도 틀릴 수 있다",
        "자체 합성 실험   /   정답은 앞 4칸 40 cm, 뒤 4칸 80 cm   /   평균 절대 오차는 여덟 칸의 절대 오차 합을 8로 나눈 값",
    )
    for j, (name, case) in enumerate(
        zip(
            ["흐린 깊이", "색 경계 일치", "오른쪽 한 칸 이동"],
            [CASES[0], CASES[3], CASES[4]],
        )
    ):
        x = 118 + 937 * j
        label(p, x, 492, name, 61, INK, 875)
        for y0, c, s in [(728, RED, "40"), (1090, BLUE, "80")]:
            line(p, (x + 90, y0), (x + 868, y0), GRID, 4)
            label(p, x, y0, s, 44, c)
        for k, (d, z) in enumerate(zip(D["truth"], case["depth"])):
            xx = x + 137 + 97 * k
            y0 = 728 + (d - 40) * 9.05
            y = 728 + (z - 40) * 9.05
            line(p, (xx, y0), (xx, y), RED, 6)
            circle(p, xx, y0, 23, PAPER, INK, 4)
            circle(p, xx, y, 14, RED if z != d else TEAL)
            txt(p, xx, 629, str(k + 1), 36, MUTE)
        label(p, x, 1244, f"허공에 뜬 점   {case['floating']}개", 48, MUTE)
        label(
            p, x, 1362, f"평균 오차   {case['mae']:g} cm", 63, RED if j == 2 else TEAL
        )
    label(
        p,
        116,
        1496,
        "빈 원은 실제 위치, 작은 점은 추정 위치다. 두 위치가 다른 칸은 붉은색으로 표시했다.",
        42,
        MUTE,
        2720,
    )
    p.save(OUT / "figure-3.png")


def notes():
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    c = Canvas(str(OUT / "notes.pdf"), pagesize=(842, 595))
    c.setTitle("AI Daily 79 · SnapBack과 오렌지의 경계")
    c.setAuthor("AI Concepts")
    for i, paragraph in enumerate(
        [
            [
                "4번 칸을 중심으로 가까운 다섯 칸에 10%, 20%, 40%, 20%, 10%의 가중치를 적용했다.",
                "과일이 70%, 벽이 30% 섞이면 40 × 0.7 + 80 × 0.3 = 52 cm다. 4번 칸의 실제 거리보다 12 cm 멀다.",
            ],
            [
                "보정망이 깊이를 수정한 뒤, 지도를 키울 때 주변의 어느 깊이를 얼마나 반영할지 학습한 규칙을 적용한다.",
                "사전 공개 논문의 360p 실험에서 VGGT의 경계 F1은 6.5에서 21.9로 올랐다. 이 점수는 아래 자체 실험의 거리 오차와 단위가 다르다.",
            ],
            [
                "5번 칸이 벽에서 오렌지로 잘못 배정되면 40 cm 오차가 난다. 8칸으로 나눈 5 cm는 흐린 지도의 평균 오차 4 cm보다 크다.",
                "색 경계를 따라 양쪽 끝값을 복사한 단순 규칙이다. SnapBack을 실행한 결과나 실제 센서의 성능으로 해석할 수 없다.",
            ],
        ],
        1,
    ):
        c.drawImage(str(OUT / f"figure-{i}.png"), 25, 124, 792, 462)
        c.setFont("KR", 11)
        c.setFillColorRGB(0.06, 0.14, 0.23)
        for j, s in enumerate(paragraph):
            assert pdfmetrics.stringWidth(s, "KR", 11) < 785
            c.drawString(52, 100 - 21 * j, s)
        c.setFont("KR", 10)
        c.setFillColorRGB(0.01, 0.42, 0.37)
        for j, (s, url) in enumerate([("SnapBack 논문", PAPER_URL), ("웹 실험", SITE)]):
            x = 52 + 132 * j
            c.drawString(x, 33, s)
            c.linkURL(url, (x, 28, x + 108, 50))
        c.showPage()
    c.save()


def pack():
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for name in ["experiment.py", "protocol.md", "README.md"]:
            z.write(HERE / name, name)
        for name in ["results.json", "measures.npz"]:
            z.write(WORK / name, name)


if __name__ == "__main__":
    draw()
    notes()
    pack()
