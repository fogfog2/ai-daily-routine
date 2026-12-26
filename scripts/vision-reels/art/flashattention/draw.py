"""Portrait graphics for the narration timeline. All positions are in full HD pixels."""

import json
from functools import cache, lru_cache
from itertools import combinations
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "results.json").read_text("utf8"))
FIRST, LAST = R["by_width"][1]
BAD = R["without_rescaling"][-1]
RAW, VALUES = R["weights"], R["values"]
COLS = ("#68aaff", "#6fe5d4", "#ffce73")
BLUE, MINT, GOLD = COLS
INK, SUB, DIM, CORAL = "#f4f6f9", "#adc0d4", "#526c86", "#ff907c"
BASE, RULE = "#0b1726", "#2a4058"
W, H = 1080, 1920
PHOTO = (
    Image.open(HERE.parent / "gradcam/input.png").convert("RGB").crop((0, 0, 224, 224))
)
BG = Image.new("RGB", (W, H), BASE)
D = ImageDraw.Draw(BG)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def mix(c1, c2, p):
    return tuple(round(a + (b - a) * p) for a, b in zip(rgb(c1), rgb(c2)))


@cache
def rgb(c):
    return ImageColor.getrgb(c) if isinstance(c, str) else c


for y in range(H):
    D.line((0, y, W, y), fill=mix(BASE, "#142941", max(0, 1 - abs(y - 640) / 810)))
for y in range(353, 1410, 48):
    for x in range(60, 1024, 48):
        D.ellipse((x, y, x + 2, y + 2), fill="#254058")


@cache
def font(size, weight):
    if isinstance(weight, str):
        return ImageFont.truetype(weight + ".ttf", size)
    f = ImageFont.truetype("NotoSansKR-VF.ttf", size)
    f.set_variation_by_axes([weight])
    return f


@lru_cache(maxsize=520)
def label(s, size, c, weight, mw):
    f = font(size, weight)
    while f.getlength(s) > mw - 2:
        size -= 1
        f = font(size, weight)
    assert size >= 28, (s, size)
    l, t, r, b = f.getbbox(s)
    g = Image.new("RGBA", (r - l + 6, b - t + 6))
    ImageDraw.Draw(g).text((3 - l, 3 - t), s, font=f, fill=c)
    return g


def text(im, x, y, s, size=44, c=INK, weight=700, a="l", mw=958):
    g = label(str(s), size, c, weight, mw)
    x = round(x - {"l": 3, "c": g.width / 2, "r": g.width - 3}[a])
    y = round(y - g.height / 2)
    assert 0 <= x <= im.width - g.width and 0 <= y <= im.height - g.height, (s, x, y)
    im.paste(g, (x, y), g)


def mid(im, y, s, size=44, c=INK, weight=700):
    text(im, 540, y, s, size, c, weight, "c")


def box(im, x, y, w, h, c=RULE):
    if w >= 1 and h >= 1:
        ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), fill=c)


def num(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


@cache
def wrap(s):
    words = s.replace("27 ÷ 7", "27\u00a0÷\u00a07").split(" ")
    for n in (1, 2, 3):
        choices = []
        for idx in combinations(range(1, len(words)), n - 1):
            lines = [
                " ".join(words[i:j]) for i, j in zip((0,) + idx, idx + (len(words),))
            ]
            widths = [font(53, 640).getlength(v) for v in lines]
            if max(widths) <= 958:
                cost = (
                    max(widths)
                    - min(widths)
                    + sum(
                        145
                        for v in lines[1:]
                        if v.startswith(("때 ", "게 ", "수 ", "더 "))
                    )
                )
                choices.append((cost, lines))
        if choices:
            return min(choices)[1]
    raise ValueError(s)


def brand(im):
    for i, c in enumerate(COLS):
        box(im, 62 + 18 * i, 100 - i * 9, 12, 14 + i * 9, c)
    text(im, 135, 96, "AI CONCEPTS", 34, INK, "segoeuib")
    text(im, 382, 96, "/   FlashAttention", 36, MINT, "segoeuib")
    box(im, 60, 157, 960, 3)


def shell(q, t, total, starts):
    im = BG.copy()
    s = q["scene"]
    brand(im)
    text(im, 1020, 96, f"{s + 1:02} / {len(starts):02}", 34, SUB, "consolab", "r")
    text(im, 55, 244, q["title"], 76, INK, 860, mw=973)
    box(im, 60, 1483, 960, 3)
    lines = wrap(q["text"])
    for i, line in enumerate(lines):
        mid(im, 1636 + 76 * (i - (len(lines) - 1) / 2), line, 53, INK, 640)
    text(
        im,
        60,
        1815,
        ["점수 행렬", "가중평균", "첫 블록", "기준 갱신", "보정 실험", "측정 결과"][s],
        34,
        MINT,
    )

    def clock(n):
        return f"{n // 60:02}:{n % 60:02}"

    text(
        im,
        1020,
        1815,
        clock(int(t)) + " / " + clock(round(total)),
        34,
        SUB,
        "consolab",
        "r",
    )
    for j, (a, b) in enumerate(zip(starts, starts[1:] + [total])):
        x = 60 + 960 * a / total
        width = 960 * (b - a) / total - 7
        box(im, x, 1866, width, 8, RULE)
        box(im, x, 1866, width * min(1, (t - a) / (b - a)), 8, MINT)
    return im


def prism(d, x, y, r, h, c):
    def diamond(at):
        return [
            (round(x), round(at - r * 0.56)),
            (round(x + r), round(at)),
            (round(x), round(at + r * 0.56)),
            (round(x - r), round(at)),
        ]

    top, bottom = diamond(y - h), diamond(y)
    for k, shade in [(1, 0.46), (2, 0.70)]:
        d.polygon((top[k], top[k + 1], bottom[k + 1], bottom[k]), mix(BASE, c, shade))
    d.polygon(top, c)


def field(im, p, mode="scan", offset=0):
    """Illustration of an 8x8 matrix, a moving 2x2 tile and its working set."""
    d = ImageDraw.Draw(im)
    step = min(15, int(16 * p))
    for i in range(8):
        for j in range(8):
            tile = i // 2 * 4 + j // 2
            hot = tile == step
            done = tile < step and mode == "scan"
            x = 540 + 57 * (j - i)
            y = 460 + 32 * (i + j) + offset
            v = 0.5 + 0.27 * sin(i * 4.2 + j * 2.1) + 0.21 * sin(i * 2.6 - j * 0.8)
            lift = 65 * (sin((16 * p - step) * pi) ** 2) if hot else 0
            col = mix("#284773", BLUE, v) if not done else "#1d354b"
            h = (16 + 77 * v) if not done else 6
            if hot:
                col = GOLD
            elif mode == "cover" and tile < step:
                col = mix("#137678", MINT, v)
            prism(d, x, y, 53, h + lift, col)


def explain(im, a, b, c="", accent=MINT):
    box(im, 60, 1050, 960, 3)
    text(im, 60, 1127, a, 43, SUB, 550)
    text(im, 56, 1241, b, 73, accent, 820, mw=966)
    if c:
        text(im, 60, 1359, c, 42, INK, 590)


def matrix(im, n, p, row=0):
    # A schematic attention matrix, not activations measured from a model.
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            w = 480 / n
            col = mix(
                "#24436b",
                BLUE,
                0.52 + 0.30 * sin(i * 4.2 + j * 2.1) + 0.17 * sin(i * 2.6 - j * 0.8),
            )
            if i == row:
                col = GOLD if j <= p * n else "#805f3b"
            box(im, 542 + j * w, 451 + i * w, w - 4, w - 4, col)
    d.rectangle((536, 445 + row * w, 1025, 451 + (row + 1) * w), outline=GOLD, width=3)


def intro(im, k, p):
    if k in (0, 5):
        field(im, p * 0.82 if k == 0 else p)
        explain(
            im,
            "한 줄의 계산이 끝나기 전에도",
            "점수를 지울 수 있을까?",
            "노란색은 지금 계산하는 블록",
            GOLD,
        ) if k == 0 else explain(
            im,
            "칩 내부의 빠른 메모리  ·  SRAM",
            "블록별로 계산하고 갱신",
            "최고 점수와 두 합만 다음 블록으로",
        )
        return
    n = 8 if k <= 2 else 16
    rows = n // 4
    row = min(n - 1, int(p * n)) if k == 1 else (2 if n == 8 else 6)
    text(im, 60, 376, "사진 조각", 40, SUB)
    text(im, 542, 376, "질의 × 키", 40, SUB)
    for j in range(n):
        x, y = j % 4, j // 4
        g = round(2 + 6 * (ease(p * 2) if k == 1 else 1))
        h = 224 // rows
        piece = PHOTO.crop((56 * x, y * h, 56 * (x + 1), (y + 1) * h))
        tile = piece.resize((108 - g, 432 // rows - g), Image.Resampling.BICUBIC)
        xy = (60 + x * 108, 480 + y * (432 // rows))
        im.paste(tile, xy)
        if j == row:
            a, b = xy
            ImageDraw.Draw(im).rectangle(
                (a - 3, b - 3, a + tile.width + 2, b + tile.height + 2),
                outline=GOLD,
                width=7,
            )
    matrix(im, n, p, row)
    if k == 4:
        for i in range(9):
            x = 130 + 790 * ((p * 2 + i * 0.06) % 1)
            box(im, x, 990, 24, 14, CORAL)
        explain(
            im,
            "표준 방식  ·  중간 행렬 저장",
            "쓰기  →  HBM  →  읽기",
            "점수와 확률을 큰 메모리로 옮기는 비용",
            CORAL,
        )
    else:
        explain(
            im,
            "노란 조각을 모든 조각과 비교합니다.",
            f"{n}  ×  {n}  =  {n * n}개",
            "조각 수 × 2     →     점수 개수 × 4"
            if n == 16
            else "조각마다 한 행씩 점수를 계산합니다.",
        )


def columns(im, weights, scale, heading, active=3, labels=None, links=False):
    """Fixed column order and axes through every change in normalization."""
    text(im, 60, 380, heading, 41, SUB, 570)
    for i in range(5):
        box(im, 60, 909 - i * 99, 960, 2, RULE)
    for i, (x, v, w, c) in enumerate(zip((220, 540, 860), VALUES, weights, COLS)):
        on = i < active
        tone = c if on else DIM
        h = w * scale if on else 0
        if links:
            ImageDraw.Draw(im).line((540, 578, x, 785), fill=tone, width=5)
        if on and h > 0:
            box(im, x - 94, 910 - h, 188, h, mix(BASE, c, 0.87))
            box(im, x - 94, 910 - h, 188, 7, c)
            box(im, x + 80, 910 - h + 7, 14, h - 7, mix(BASE, c, 0.65))
        y = 910 - h - 56 if not links else 827
        val = labels[i] if labels else num(w)
        text(im, x, y, val if on else "…", 58, tone, 800, "c", 300)
        text(
            im,
            x,
            981,
            f"V = {v}" if on or scale == 99 else "다음 블록",
            43,
            INK if on else SUB,
            650,
            "c",
            286,
        )
    if links:
        box(im, 426, 481, 228, 105, "#244565")
        mid(im, 532, "질의 Q", 50, INK)


def single(im, k, p):
    if k == 0:
        matrix(im, 8, p, 2)
        text(im, 60, 544, "한 행", 62, GOLD)
        box(im, 245, 544, 283, 4, GOLD)
        explain(
            im,
            "특정 위치에서 보는 관계",
            "질의 하나 → 점수 한 줄",
            "한 줄로 출력 하나를 구합니다.",
        )
        return
    if k < 3:
        columns(
            im,
            [0] * 3,
            0,
            "설명용 예시   /   키 3개 · 값은 각각 숫자 하나",
            labels=["키 1", "키 2", "키 3"],
            links=True,
        )
        explain(
            im,
            "질의와 키의 내적에 배율을 적용한 점수",
            "0          ln 2          ln 4",
            "각 점수에 대응하는 값 V는 1, 3, 5",
        )
        return
    # Reveal whole bars. An interpolated number here would be a fictitious measurement.
    visible = min(3, 1 + int(p * 3.8)) if k == 3 else 3
    columns(
        im,
        RAW,
        99,
        "지수 가중치  ·  정규화 전" if k != 6 else "정규화된 비율  ·  softmax",
        active=visible,
        labels=["1/7", "2/7", "4/7"] if k == 6 else None,
    )
    if k <= 4:
        explain(
            im,
            "점수 s에 지수 함수 적용" if k == 3 else "가중치가 결정하는 비중",
            "exp(s)   →   1,  2,  4" if k == 3 else "4 ÷ 1 = 4배",
            "점수는 각각 0, ln 2, ln 4" if k == 3 else "값 5의 비중은 값 1의 네 배",
            GOLD,
        )
    elif k == 5:
        explain(
            im,
            "가중합  =  1 × 1  +  2 × 3  +  4 × 5",
            "1 + 6 + 20 = 27",
            "가중치의 합  =  1 + 2 + 4  =  7",
        )
    elif k == 6:
        explain(
            im,
            "세 가중치를 합계 7로 나누면",
            "1/7 + 2/7 + 4/7 = 1",
            "비율에 맞춰 세 값을 섞습니다.",
        )
    else:
        explain(
            im,
            "출력  =  가중합 ÷ 가중치의 합",
            f"27 ÷ 7  ≈  {R['reference']:.3f}",
            "이 답을 블록별 계산과 비교합니다.",
            GOLD,
        )


def first(im, k, p):
    alpha = 0 if k < 3 else 1
    w = [raw + (local - raw) * alpha for raw, local in zip(RAW, FIRST["local"])]
    labels = ["1 → 0.5", "2 → 1", ""] if k == 3 else None
    columns(
        im,
        w + [0],
        193,
        "첫 블록  ·  가중치" if k < 3 else "최고 점수를 뺀 뒤의 가중치",
        2,
        labels,
    )
    terms = [
        (
            "두 칸의 점수는 0과 ln 2",
            "최고 점수   m = ln 2",
            "세 번째 칸은 아직 읽지 않습니다.",
        ),
        (
            "큰 양수를 지수 함수에 넣으면",
            "exp(1000)  ≈  1.97 × 10⁴³⁴",
            "64비트 실수가 표현할 수 있는 범위를 초과",
        ),
        (
            "최댓값 m을 빼면 가장 큰 점수는 0",
            "exp(s − m)  ≤  1",
            "공통 기준으로 크기를 줄여도 비율은 같습니다.",
        ),
        (
            "두 가중치를 모두 2로 나눕니다.",
            "1  →  0.5       2  →  1",
            "첫 번째와 두 번째의 비율은 여전히 1 대 2",
        ),
        (
            "가중치의 합  =  0.5 + 1  =  1.5",
            "0.5 × 1 + 1 × 3 = 3.5",
            "각 가중치와 값 V를 곱해서 더한 가중합",
        ),
    ]
    if k == 5:
        box(im, 60, 1050, 960, 3)
        mid(im, 1123, "다음 블록으로 넘기는 세 가지", 42, SUB)
        for i, (v, desc) in enumerate(
            zip(
                ("ln 2", FIRST["denom"], FIRST["num"]),
                ("최고 점수", "가중치의 합", "가중합"),
            )
        ):
            text(im, 220 + 320 * i, 1243, v, 70, MINT, 810, "c")
            text(im, 220 + 320 * i, 1355, desc, 40, INK, 610, "c")
    else:
        explain(im, *terms[k])


def merge(im, k, p):
    a = 0 if k < 3 else 1
    b = 0 if k < 4 else 1
    w = [v * (1 - a + a * LAST["scale"]) for v in FIRST["local"]] + [b]
    if k < 3:
        columns(im, RAW, 99, "원래의 지수 가중치  ·  세 번째 칸을 열면")
    else:
        labels = ["0.5 → 0.25", "1 → 0.5", ""] if k == 3 else ["0.25", "0.5", "1"]
        columns(im, w, 193, "새 기준으로 환산한 가중치", 3 if k >= 4 else 2, labels)
    terms = [
        (
            "최고 점수가 바뀌었습니다.",
            "ln 2    →    ln 4",
            "마지막 값 5에 가장 높은 점수가 붙습니다.",
        ),
        ("새 기준 m = ln 4", "exp(ln 4 − ln 4) = 1", "새 블록의 가중치는 1"),
        (
            "기존 기준을 새 기준에 맞추는 비율",
            "2 ÷ 4 = 0.5",
            "보정 계수  =  exp(이전 최댓값 − 새 최댓값)",
        ),
        (
            "이전 두 합에 같은 보정 계수 적용",
            "1.5 × 0.5 = 0.75",
            "가중합도   3.5 × 0.5 = 1.75",
        ),
        (
            "가중치의 합   0.75 + 1 = 1.75",
            "1.75 + 1 × 5 = 6.75",
            "보정한 가중합에 마지막 항을 더합니다.",
        ),
        (
            "블록별 출력  =  가중합 ÷ 가중치의 합",
            f"{LAST['num']} ÷ {LAST['denom']} = 27 ÷ 7",
            f"한꺼번에 계산한 값과 동일    ≈ {LAST['output']:.3f}",
        ),
    ]
    explain(im, *terms[k], accent=GOLD if k < 3 else MINT)


def compare(im, k, p):
    for j, (row, top) in enumerate(((LAST, 431), (BAD, 761))):
        a = row["scale"]
        w = [v * a for v in FIRST["local"]] + row["local"]
        text(
            im,
            60,
            top,
            "두 합을 보정" if not j else "보정 생략",
            48,
            MINT if not j else CORAL,
        )
        if j and k == 0:
            text(im, 1020, top, "?", 56, CORAL, 730, "r")
            box(im, 60, top + 65, 960, 112, RULE)
            continue
        text(
            im,
            1020,
            top,
            f"{num(row['num'])} ÷ {num(row['denom'])}  ≈  {row['output']:.3f}",
            43,
            INK,
            730,
            "r",
            565,
        )
        x = 60
        for i, (v, c) in enumerate(zip(w, COLS)):
            size = round(960 * v / sum(w))
            box(im, x, top + 65, size - 4, 112, c)
            text(
                im,
                x + size / 2,
                top + 119,
                f"{v / sum(w):.0%}",
                42,
                BASE,
                820,
                "c",
                size - 16,
            )
            text(
                im,
                x + size / 2,
                top + 227,
                f"값 {VALUES[i]}",
                36,
                SUB,
                630,
                "c",
                size - 16,
            )
            x += size
    if k == 0:
        explain(
            im,
            "보정 계수를 1로 고정하면",
            "앞의 두 합은 그대로",
            "마지막 값의 비중은 어떻게 달라질까요?",
            CORAL,
        )
    elif k <= 2:
        explain(
            im,
            "보정을 생략한 경우",
            f"8.5 ÷ 2.5 = {BAD['output']:.1f}",
            "마지막 값의 비중이 약 57%에서 40%로 감소",
            CORAL,
        )
    elif k == 3:
        explain(
            im,
            "최고 점수가 바뀌면 두 합을 함께 조정",
            "이전 점수는 버려도 됩니다",
            "다음 블록에는 최고 점수와 두 합만 전달",
        )
    else:
        explain(
            im,
            "블록 크기 1, 2, 3을 같은 입력으로 비교",
            "모두 약 3.857",
            "계산 순서에 따라 끝자리에는 차이가 날 수 있습니다.",
        )
    if k == 2:
        for j, row in enumerate((LAST, BAD)):
            length = round(960 * (1 - row["local"][0] / row["denom"]))
            box(im, 60, 431 + j * 330 + 182, length, 6, INK)


def paper(im, k, p):
    if k >= 5:
        field(im, (p + int(k == 6)) * 0.5)
        explain(
            im,
            "모든 쌍의 점수 계산은 유지",
            "블록마다 기준과 두 합 갱신",
            "큰 메모리에 점수표 전체를 쓰지 않습니다.",
        )
        return
    text(im, 60, 381, "A100   /   GPT-2 medium", 48, INK, "segoeuib")
    text(
        im,
        60,
        467,
        "길이 1,024   ·   배치 64   ·   헤드 16개   ·   차원 64",
        37,
        SUB,
        560,
    )
    for i, (key, title, unit) in enumerate(
        (("HBM_GB", "HBM 읽기와 쓰기", "GB"), ("runtime_ms", "실행 시간", "ms"))
    ):
        y = 593 + i * 390
        vals = R["paper"][key]
        focus = k == i + 2 or k >= 4
        text(im, 60, y, title, 48, GOLD if focus else INK)
        if k == i + 2:
            ratio = 100 * (1 - vals[1] / vals[0])
            text(im, 1020, y, f"약 {ratio:.0f}% 감소", 43, GOLD, 720, "r")
        for j, v in enumerate(vals):
            f = 1
            tone = BLUE if j == 0 else MINT
            if k == i + 2:
                glow = ease((p - 0.42) * 4)
                tone = mix(DIM, tone, 1 - 0.68 * (1 - glow if j else glow))
            elif k in (2, 3):
                tone = DIM
            y1 = y + 97 + 110 * j
            text(im, 60, y1, ["표준", "FlashAttention"][j], 36, tone, 700, mw=264)
            box(im, 341, y1 - 25, 449, 50, RULE)
            box(im, 341, y1 - 25, 449 * v / vals[0] * f, 50, tone)
            text(im, 1020, y1, f"{v} {unit}", 44, INK, "segoeuib", "r", 221)
    if k == 4:
        mid(im, 1345, "모델 전체의 속도는 별도 측정이 필요합니다.", 41, GOLD, 650)
    else:
        mid(im, 1345, "어텐션의 순전파와 역전파를 합친 수치", 41, SUB, 550)


def frame(q, t, total, starts):
    im = shell(q, t, total, starts)
    s, k = q["scene"], q["index"]
    p = max(0, min(1, (t - q["start"]) / (q["until"] - q["start"])))
    (intro, single, first, merge, compare, paper)[s](im, k, p)
    label = (
        "모식도  ·  사진 조각과 점수 행렬"
        if not s and k in (1, 2, 3, 4)
        else "모식도  ·  블록 처리 순서"
        if not s or (s == 5 and k >= 5)
        else "논문 측정값  ·  Dao 외, 2022, 그림 2 왼쪽"
        if s == 5
        else "직접 계산  ·  질의 1개와 값 3개로 단순화한 예시"
    )
    mid(im, 1434, label, 32, SUB, 520)
    return im


def poster():
    im = BG.copy()
    brand(im)
    text(im, 1020, 96, "30", 38, GOLD, "consolab", "r")
    text(im, 55, 332, "점수표를 지워도", 112, INK, 860)
    text(im, 55, 490, "답이 같을까?", 134, GOLD, 880)
    field(im, 0.56, "cover", 399)
    box(im, 60, 1460, 960, 3)
    text(im, 58, 1579, "FlashAttention", 99, MINT, "segoeuib")
    text(im, 60, 1720, "한 줄로 따라가는 온라인 소프트맥스", 53, INK, 660)
    return im
