"""Print plates and replay bundle for the same sticker-location test."""

from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
import PIL, numpy as np, sys
from film import (
    OUT,
    HERE,
    WORK,
    D,
    DATA,
    CASES,
    COUNT,
    txt,
    line,
    box,
    roundbox,
    IMGS,
    MEAN,
    rgb,
)

PAPER_URL = "https://arxiv.org/html/2612.47016v1"
SITE = "https://fogfog2.github.io/ai-concepts/docs/seu-memory.html#experiment"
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
    label(p, 114, 105, "AI DAILY     /     80      +      SEU-MEM", 45, TEAL)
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
        "448토큰으로 얼마나 멀리 기억할까?",
        "최근 두 장의 특징은 그대로 둔다. 과거에 쓰는 320토큰을 다르게 나눴다. 칸의 번호는 상자가 지나간 순서다.",
    )
    tile(p, 115, 444, IMGS[1], (878, 878))
    label(p, 119, 1435, "8번째  ·  왼쪽에 큰 스티커", 52, TEAL)
    for i, fmt in enumerate(["장면당 64토큰", "과거 장면당 16토큰"]):
        y = 466 + i * 561
        label(p, 1154, y, fmt, 61)
        txt(p, 2875, y, f"보관한 시점   {len(D['keep'][i])}곳", 60, TEAL, "b", "r")
        for n in range(22):
            x = 1161 + n % 11 * 157
            ym = y + 89 + n // 11 * 140
            ok = n + 1 in D["keep"][i]
            roundbox(
                p,
                x,
                ym,
                132,
                120,
                16,
                BLUE if n > 19 else TEAL if ok else "#e0e6e7",
                RED if n == 7 else None,
                9,
            )
            txt(p, x + 66, ym + 59, n + 1, 54, PAPER if ok else MUTE, "mb")
        label(
            p,
            1152,
            y + 442,
            [
                "최근 2 × 64   +   과거 5 × 64   =   448",
                "최근 2 × 64   +   과거 20 × 16   =   448",
            ][i],
            50,
            MUTE,
            1700,
        )
    p.save(OUT / "figure-1.png")
    p = page(
        2,
        "스티커가 작아지면 왜 기억에서 빠질까?",
        "자체 합성 실험   /   8번째 상자   /   좌우 입력 2쌍   /   숫자는 원본에서의 위치, ‘평균’은 현재 상자의 평균 색이다.",
    )
    for i, px in enumerate((80, 24)):
        y = 397 + 575 * i
        tile(p, 118, y, IMGS[1 + i * 2], (510, 510))
        label(p, 736, y + 86, f"스티커 한 변   {px} px", 57, INK, 959)
        rank = CASES[7 + i * 22]["ranks"][0]
        label(p, 736, y + 240, f"64칸 중 {rank}위", 82, TEAL if i == 0 else RED)
        label(
            p,
            736,
            y + 401,
            ["상위 15칸에 포함", "상위 15칸에서 제외"][i],
            54,
            MUTE,
            842,
        )
        for z, k in enumerate(D["top"][i] + [-1]):
            x = 1673 + z % 8 * 149
            yy = y + 65 + z // 8 * 205
            col = rgb(MEAN[1 + 2 * i, k] if k >= 0 else MEAN[1 + 2 * i].mean(0))
            roundbox(p, x, yy, 134, 169, 17, col)
            txt(
                p,
                x + 67,
                yy + 83,
                k + 1 if k >= 0 else "평균",
                47,
                INK if k == 1 else PAPER,
            )
    p.save(OUT / "figure-2.png")
    p = page(
        3,
        "같은 방법으로 줄여도 스티커 크기에 따라 달라진다",
        "자체 계산   /   크기별로 같은 22개 시점을 비교했다. 좌우 입력의 저장값 차이를 센 결과이며, 모델의 질문 정답률과는 다르다.",
    )
    for i, px in enumerate((80, 24)):
        y = 446 + 549 * i
        label(p, 118, y, ["큰 스티커", "작은 스티커"][i] + f"    {px} px", 56, INK)
        for m, k in enumerate(("full", "pooled")):
            yy = y + 98 + m * 159
            label(p, 119, yy + 61, ["원래 64칸", "요약 16칸"][m], 49, MUTE)
            for j, v in enumerate(CASES[i * 22 : (i + 1) * 22]):
                col = TEAL if v[k] else "#e3eaeb"
                x = 493 + 94 * j
                roundbox(p, x, yy, 80, 124, 10, col)
                txt(p, x + 40, yy + 60, j + 1, 41, PAPER if v[k] else MUTE, "mb")
            txt(
                p,
                2870,
                yy + 60,
                f"{COUNT[i][m]} / 22",
                62,
                TEAL if m == 0 or i == 0 else RED,
                "mb",
                "r",
            )
        if not i:
            line(p, (118, 930), (2870, 930), GRID, 3)
    label(
        p,
        120,
        1481,
        "초록색은 좌우를 구별한 경우, 회색은 저장값이 같은 경우다. 번호는 스티커가 나타난 순서다.",
        43,
        MUTE,
        2720,
    )
    p.save(OUT / "figure-3.png")


def notes():
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    c = Canvas(str(OUT / "notes.pdf"), pagesize=(842, 595))
    c.setTitle("AI Daily 80 · SEU-Mem과 딸기 상자")
    c.setAuthor("AI Concepts")
    for i, paragraph in enumerate(
        [
            [
                "빨간 테두리는 질문의 대상인 8번째 상자다. 파란색은 마지막 두 장, 초록색은 과거 기록이다. 회색 자리는 기록에 없다.",
                "두 방식 모두 오래된 기록부터 지운다. 칸의 수를 비교하기 위해 계산에 쓴 특징 수만 맞췄다. 실제 메모리 바이트 수는 다를 수 있다.",
            ],
            [
                "이전 상자의 평균 색과 각 칸의 RGB 평균 사이의 거리를 구한다. 차이가 큰 15칸의 색과 번호를 남기고 상자 평균을 더한다.",
                "좌우 위치만 바꿔도 전체 평균은 같다. 큰 스티커가 있던 2번 칸은 보관되지만 작은 스티커가 있던 칸은 선택되지 않는다.",
            ],
            [
                "큰 스티커의 좌우를 구별한 경우는 7개에서 22개로 늘었고 작은 스티커는 7개에서 2개로 줄었다. 실제 SEU-Mem 모델은 실행하지 않았다.",
                "논문 표 3의 영상 퀴즈 500개에서 SEU-Unnorm Prior의 정답률은 43.8%에서 46.8%로 올랐다. 같은 448토큰을 읽은 조건이다.",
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
        for j, (s, url) in enumerate([("SEU-Mem 논문", PAPER_URL), ("웹 실험", SITE)]):
            x = 52 + 132 * j
            c.drawString(x, 33, s)
            c.linkURL(url, (x, 28, x + 108, 50))
        c.showPage()
    c.save()


def pack():
    IMGS[0].save(OUT / "tray.png")
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for name in ["experiment.py", "protocol.md", "README.md"]:
            z.write(HERE / name, name)
        z.writestr(
            "versions.txt",
            f"Python {sys.version.split()[0]}\nNumPy {np.__version__}\nPillow {PIL.__version__}\n",
        )
        for name in [
            "results.json",
            "measures.npz",
            "blank.png",
            "large-L.png",
            "large-R.png",
            "small-L.png",
            "small-R.png",
        ]:
            z.write(WORK / name, name)


if __name__ == "__main__":
    draw()
    notes()
    pack()
