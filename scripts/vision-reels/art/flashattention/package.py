"""Print the same row calculations and paper measurements as three vector plates."""

import json
from pathlib import Path
from subprocess import run
from zipfile import ZIP_DEFLATED, ZipFile

import experiment
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[4] / "ai-concepts/media/vision/flashattention-online"
R = json.loads((HERE / "results.json").read_text("utf8"))
FIRST, LAST = R["by_width"][1]
MISS = R["without_rescaling"][-1]
P = R["paper"]
INK = "#0a273a"
MUTED = "#496072"
RULE = "#c6d4d9"
BLUE = "#245eaa"
JADE = "#00786b"
RUST = "#b04924"
COL = [BLUE, JADE, RUST]
W, H = landscape(A4)


def txt(x, y, s, sz=14, c=INK, b=False, align="l", limit=None):
    font = "bold" if b else "regular"
    wide = fonts.stringWidth(str(s), font, sz)
    assert wide <= (limit or W - 80), s
    pos = x - {"l": 0, "c": wide / 2, "r": wide}[align]
    assert pos >= 35 and pos + wide <= W - 35, (s, pos, wide)
    doc.setFillColor(HexColor(c))
    doc.setFont(font, sz)
    doc.drawString(pos, H - y, str(s))


def bar(x, y, w, h, c=RULE):
    doc.setFillColor(HexColor(c))
    doc.rect(x, H - y - h, w, h, fill=1, stroke=0)


def header(n, title, desc):
    txt(42, 45, "AI CONCEPTS    /    30    /    FlashAttention", 13, JADE, True)
    txt(W - 42, 45, f"{n:02}    /    03", 13, MUTED, True, "r")
    bar(42, 60, W - 84, 1)
    txt(40, 109, title, 31, INK, True)
    txt(42, 145, desc, 14, MUTED)


def foot(s, source, url):
    bar(42, 465, W - 84, 1)
    txt(42, 505, s, 16, INK, True)
    txt(42, 555, source, 11, MUTED)
    doc.linkURL(url, (42, H - 562, W - 42, H - 537), relative=0)
    doc.showPage()


def row():
    header(
        1,
        "한 줄의 점수로 가중평균 구하기",
        "직접 계산   /   질의 1개와 키 3개를 비교한다. 값 V는 숫자 하나로 단순화했다.",
    )
    for x, s in zip(
        [44, 175, 305, 640, 774], ["위치", "점수 s", "가중치 exp(s)", "값 V", "곱"]
    ):
        txt(x, 199, s, 14, MUTED, True)
    for i, (v, w, z) in enumerate(zip(R["values"], R["weights"], R["products"])):
        y = 250 + i * 60
        bar(42, y - 35, W - 84, 0.7)
        txt(44, y, i + 1, 18)
        txt(175, y, ["0", "ln 2", "ln 4"][i], 18)
        bar(305, y - 16, w * 58, 17, COL[i])
        txt(315 + w * 58, y, f"{w:g}", 17, COL[i], True)
        txt(647, y, v, 18)
        txt(790, y, f"{z:g}", 18, INK, True, "r")
    txt(44, 432, "출력", 19, JADE, True)
    txt(
        175,
        432,
        f"가중합 ÷ 가중치의 합    =    {sum(R['products']):g} ÷ {sum(R['weights']):g}    (약 {R['reference']:.3f})",
        21,
        JADE,
        True,
    )
    foot(
        "각 가중치를 7로 나누면 합이 1이 된다. 이 비율로 세 값을 섞으면 27/7을 얻는다.",
        "계산 근거    Dao 외 (2022), FlashAttention, 알고리즘 1   ·   arxiv.org/abs/2205.14135",
        "https://arxiv.org/abs/2205.14135",
    )


def merge():
    header(
        2,
        "더 높은 점수를 만나면 두 합을 함께 줄인다",
        "직접 계산   /   같은 한 행을 두 칸과 한 칸으로 나눈다. 둘째 블록에서 최고 점수가 ln 2에서 ln 4로 바뀐다.",
    )
    for x, t in zip(
        (44, 340, 533, 783), ("계산 단계", "이전 합에 곱한 값", "가중치의 합", "가중합")
    ):
        txt(x, 201, t, 14, MUTED, True, "l" if x == 44 else "r")
    for i, (name, entry, c) in enumerate(
        [
            ("첫 두 칸", FIRST, INK),
            ("마지막 칸 포함", LAST, JADE),
            ("보정 생략", MISS, RUST),
        ]
    ):
        y = 253 + i * 57
        bar(42, y - 35, W - 84, 0.7)
        for x, t in zip(
            (44, 340, 533, 783),
            (
                name,
                "·" if not i else f"{entry['scale']:g}",
                entry["denom"],
                entry["num"],
            ),
        ):
            txt(x, y, t, 18, c, True, "l" if x == 44 else "r")
    txt(44, 427, f"보정 후    6.75 ÷ 1.75  (약 {LAST['output']:.3f})", 19, JADE, True)
    txt(454, 427, f"보정 생략    8.5 ÷ 2.5 = {MISS['output']:.1f}", 19, RUST, True)
    foot(
        "이전 두 합에 exp(ln 2 - ln 4) = 0.5를 곱한 다음, 마지막 가중치 1과 가중합 5를 더한다.",
        "입력 1행   ·   블록 크기 1, 2, 3에서 기준과 절대 차이 1e-12 이내   ·   공식 구현 github.com/Dao-AILab/flash-attention",
        "https://github.com/Dao-AILab/flash-attention",
    )


def chart():
    header(
        3,
        "메모리로 옮긴 양과 실행 시간",
        "논문 측정값   /   A100 · GPT-2 medium 어텐션 순전파와 역전파 합계 · 길이 1,024 · 배치 64 · 헤드 16개 · 차원 64",
    )
    for i, (name, key, unit) in enumerate(
        [("HBM 읽기와 쓰기", "HBM_GB", "GB"), ("실행 시간", "runtime_ms", "ms")]
    ):
        y = 197 + 141 * i
        a, b = P[key]
        txt(42, y, name, 18, INK, True)
        txt(790, y, f"약 {100 * (1 - b / a):.0f}% 감소", 16, JADE, True, "r")
        for j, v in enumerate((a, b)):
            t = y + 45 + j * 41
            txt(42, t, ["표준 어텐션", "FlashAttention"][j], 14, COL[j], True)
            bar(202, t - 16, 434, 18, "#e8eff2")
            bar(202, t - 16, 434 * v / a, 18, COL[j])
            txt(790, t, f"{v} {unit}", 17, COL[j], True, "r")
    foot(
        "막대는 각 항목의 표준 어텐션을 기준으로 그렸다. 모델 전체의 속도는 별도로 측정해야 한다.",
        "자료    Dao 외 (2022), FlashAttention, 그림 2 왼쪽   ·   arxiv.org/pdf/2205.14135#page=6",
        P["source"],
    )


if __name__ == "__main__":
    assert R == experiment.run()
    for name, file in (("regular", "malgun"), ("bold", "malgunbd")):
        fonts.registerFont(TTFont(name, "C:/Windows/Fonts/" + file + ".ttf"))
    fn = OUT / "flashattention.pdf"
    doc = Canvas(str(fn), pagesize=(W, H), invariant=1)
    doc.setTitle("FlashAttention · 한 줄의 점수로 확인하는 온라인 소프트맥스")
    doc.setAuthor("AI Concepts")
    row()
    merge()
    chart()
    doc.save()
    pages = PdfReader(fn).pages
    assert len(pages) == 3 and all("FlashAttention" in p.extract_text() for p in pages)
    run(["pdftoppm", "-scale-to", "3000", "-png", fn, OUT / "figure"], check=True)
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for f in ("REPRODUCE.md", "experiment.py", "results.json"):
            z.write(HERE / f, f)
        for i in range(1, 4):
            z.write(OUT / f"figure-{i}.png", f"figure-{i}.png")
