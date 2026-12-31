"""Export plates, print notes, lossless web images and a reproducibility kit."""

from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from film import OUT, HERE, WORK, CASES, txt, line, arrow, pic, mark, delta

INK, T, M, R = "#122337", "#006a5f", "#465f70", "#b1421c"
PAPER, GRID = "#f8f9f6", "#bdcdcf"
paper = "https://arxiv.org/html/2607.10495v1"
repo = "https://github.com/filippawlicki/nanovsr/tree/73caf14d6ddf9fd115165c5546be62aacf49b6a2"
notes = [
    [
        "원본을 오른쪽으로 한 픽셀씩 옮겨 자르고 바이큐빅으로 축소했다. 원본에서 한 칸은 저해상도 입력에서 0.25칸이다.",
        "이동과 정지 조건에서 현재 화면은 같다. 앞선 일곱 장의 영향만 보려면 같은 단방향 모델의 상태를 초기화한 결과와 비교한다.",
    ],
    [
        "단방향은 과거 상태를 현재 특징에 더한 뒤 합성곱으로 갱신한다. 영상에 쓴 상태 지도는 채널별 절댓값의 평균이다.",
        "양방향은 미래도 쓴다. 30 fps에서 가운데 화면 뒤의 일곱 장을 모으는 시간은 약 233 ms다. 기기의 실행 시간은 별도로 잰다.",
    ],
    [
        "PSNR은 각 영역의 RGB 평균제곱오차를 데시벨로 바꾼 값이다. 초기화 점수와 유지 점수의 차이는 반올림하기 전에 계산했다.",
        "정지한 장면에서는 전체와 국소 변화의 부호가 갈린다. 한 사진의 작은 차이로 눈에 보이는 개선이나 식품 판별 성능을 단정할 수 없다.",
    ],
]


def sheet(n, title, foot):
    p = Image.new("RGB", (3000, 1750), PAPER)
    txt(
        p,
        110,
        103,
        "AI CONCEPTS     /     83     +     ON-DEVICE SUPER-RESOLUTION",
        45,
        T,
        "en",
        "l",
        2400,
    )
    txt(p, 2880, 103, f"0{n}    /    03", 46, M, "mb", "r")
    line(p, (110, 166), (2890, 166), T, 5)
    txt(p, 110, 286, title, 92, INK, "b", "l", 2770)
    line(p, (110, 1550), (2890, 1550), GRID, 4)
    txt(p, 110, 1642, foot, 45, M, "r", "l", 2770)
    return p


def tile(p, k, x, y, w, roi=False, error=False):
    im = pic(k, roi, error)
    p.paste(
        im.resize(
            (w, w),
            Image.Resampling.NEAREST
            if im.width == 112 or error
            else Image.Resampling.BICUBIC,
        ),
        (x, y),
    )


def draw():
    p = sheet(
        1,
        "딸기 씨 끝의 가는 선은 어디까지 남을까?",
        "사진 1장    /    Scott Bauer · USDA ARS K9188-1    /    같은 중앙 프레임    /    네 귀퉁이 표시는 원본의 중앙 160 × 160 px",
    )
    for i, (k, name, desc) in enumerate(
        [
            ("gt", "원본", "448 × 448 px"),
            ("input", "축소한 입력", "112 × 112 px"),
            ("shift_bicubic", "바이큐빅으로 확대", "448 × 448 px"),
        ]
    ):
        x = 110 + i * 945
        txt(p, x + 440, 456, name, 57, T)
        tile(p, k, x, 540, 880)
        mark(p, x + 283, 823, 314, "#81ffe9")
        txt(p, x + 440, 1484, desc, 46, INK)
    p.save(OUT / "figure-1.png")
    p = sheet(
        2,
        "이전 화면에서 추출한 특징을 다음 화면으로 넘긴다",
        "NanoVSR-226k-ONEWAY    /    사진 1장 · 1 px씩 이동    /    상태는 32채널의 절댓값 평균, 청록이 밝을수록 큼 (0~0.60)",
    )
    for i, (k, name, desc) in enumerate(
        [
            ("shift_history", "직전 상태", "이전 7장의 정보"),
            ("input", "현재 입력", "특징을 뽑아 직전 상태와 합산"),
            ("shift_current", "갱신된 상태", "다음 화면에도 사용"),
            ("shift_past", "복원 결과", "가로와 세로 각 4배"),
        ]
    ):
        x = 110 + i * 722
        txt(p, x + 302, 512, name, 60, T)
        tile(p, k, x, 608, 604)
        txt(p, x + 302, 1306, desc, 44, INK, width=650)
        if i == 0:
            txt(p, x + 662, 910, "+", 96, T, "mb")
        elif i != 3:
            arrow(p, (x + 620, 910), (x + 701, 910), T, 8, 31)
    txt(
        p,
        1500,
        1455,
        "합성곱 블록의 세 경로를 하나로 병합   →   픽셀 셔플로 두 번 확대   →   쌍선형 보간 결과에 보정값 추가",
        49,
        M,
        width=2740,
    )
    p.save(OUT / "figure-2.png")
    p = sheet(
        3,
        "전체 점수가 올라도 씨 주변 오차는 커질 수 있다",
        "사진 1장    /    CPU FP32 · RGB 8비트    /    PSNR이 높을수록 원본과 가까움    /    오차 밝기 범위는 채널 평균 절댓값 0~16",
    )
    for i, (k, s) in enumerate([("shift", "1 px씩 이동"), ("still", "같은 화면 반복")]):
        y = 577 + i * 481
        txt(p, 110, y + 182, s, 53, INK, "b", "l", 426)
        for j, (method, name) in enumerate(
            [("reset", "초기화 오차"), ("past", "유지 오차")]
        ):
            x = 586 + j * 453
            if i == 0:
                txt(p, x + 191, 466, name, 43, M)
            tile(p, k + "_" + method, x, y, 382, True, True)
        for j, name in enumerate(["전체 변화", "씨 주변 변화"]):
            x = 1777 + 718 * j
            if i == 0:
                txt(p, x, 466, name + " (dB)", 49, M)
            v = delta(k, j)
            txt(p, x, y + 140, f"{v:+.3f}", 86, T if v >= 0 else R, "mb")
            row = CASES[k]
            txt(p, x, y + 275, f"{row['reset'][j]:.3f} → {row['past'][j]:.3f}", 48, INK)
    p.save(OUT / "figure-3.png")


def pdf():
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    c = Canvas(str(OUT / "notes.pdf"), pagesize=(842, 595))
    c.setTitle("온디바이스 초해상도 · NanoVSR 실험 노트")
    c.setAuthor("AI Concepts")
    for i, lines in enumerate(notes, 1):
        c.drawImage(str(OUT / f"figure-{i}.png"), 25, 124, 792, 462)
        c.setFont("KR", 11)
        c.setFillColorRGB(0.07, 0.13, 0.21)
        for j, s in enumerate(lines):
            assert pdfmetrics.stringWidth(s, "KR", 11) < 752, s
            c.drawString(54, 99 - 21 * j, s)
        c.setFont("KR", 10)
        c.setFillColorRGB(0.01, 0.4, 0.34)
        for j, (s, url) in enumerate(
            [
                ("NanoVSR 원 논문", paper),
                ("공식 구현", repo),
                (
                    "실험 사진 출처",
                    "https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg",
                ),
                (
                    "웹 실험",
                    "https://fogfog2.github.io/ai-concepts/docs/super-resolution.html#experiment",
                ),
            ]
        ):
            x = 54 + j * 137
            c.drawString(x, 34, s)
            c.linkURL(url, (x, 29, x + 110, 48))
        c.showPage()
    c.save()


def web():
    folder = OUT / "samples"
    folder.mkdir(exist_ok=True)
    pic("gt").save(folder / "gt.png")
    for k in CASES:
        for name in (
            ("bicubic", "reset", "past", "both") if k == "shift" else ("past", "both")
        ):
            stem = k + "_" + name
            for error in [False, True]:
                pic(stem, False, error).save(
                    folder / (stem + ("-err" if error else "") + ".png")
                )


if __name__ == "__main__":
    draw()
    pdf()
    web()
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for name in [
            "experiment.py",
            "protocol.md",
            "README.md",
            "scenes.md",
            "story.txt",
        ]:
            z.write(HERE / name, name)
        for name in ["results.json", "measures.npz"]:
            z.write(WORK / name, name)
        z.write(HERE.parent / "produce-lab/strawberry.jpg", "strawberry.jpg")
