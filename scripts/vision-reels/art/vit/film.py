"""Render a single portrait lesson from measured ViT activations and a timed voice track."""

import argparse
import json
import math
import shutil
import subprocess
from functools import cache
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "measurements.json").read_text("utf8"))
PROFILE = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))
PHOTO = (
    Image.open(HERE.parent / "gradcam/input.png").convert("RGB").crop((0, 0, 224, 224))
)
FPS = 24
MINT, GOLD, BLUE = "#7DE7CD", "#FFCC80", "#8FBCFF"
INK, MUTED, BG, LINE = "#F4F7F5", "#B0C0C6", "#0B1921", "#314954"
EYE = 74
MOVED = DATA["order"].index(EYE)


@cache
def font(size, latin=False):
    return ImageFont.truetype("segoeuib.ttf" if latin else "malgunbd.ttf", size)


def text(d, x, y, value, size=30, color=INK, anchor="mm", width=632, latin=False):
    while d.textlength(value, font=font(size, latin)) > width:
        size -= 1
    d.text((x, y), value, font=font(size, latin), fill=color, anchor=anchor)


def smooth(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    return round(a + (b - a) * t)


def tile(i):
    return i % 14, i // 14


@cache
def piece(i, side):
    x, y = tile(i)
    return PHOTO.crop((16 * x, 16 * y, 16 * x + 16, 16 * y + 16)).resize(
        (side, side), Image.Resampling.NEAREST
    )


@cache
def mosaic(side, shuffled=False):
    image = Image.new("RGB", (side, side), BG)
    if not shuffled:
        return PHOTO.resize((side, side), Image.Resampling.LANCZOS)
    w = side // 14
    for index, source in enumerate(DATA["order"]):
        x, y = tile(index)
        image.paste(piece(source, w), (x * w, y * w))
    return image


def grid(d, left, top, step, progress=1):
    length = 14 * step
    for i in range(15):
        p = step * i
        edge = round(length * smooth(progress * 1.6 - i * 0.04))
        d.line((left + p, top, left + p, top + edge), "#CEEDE6", 1)
        d.line((left, top + p, left + edge, top + p), "#CEEDE6", 1)


def shuffle(image, amount):
    if amount <= 0 or amount >= 1:
        image.paste(mosaic(588, amount >= 1), (66, 238))
        return
    image.paste(mosaic(588), (66, 238))
    for dest, source in enumerate(DATA["order"]):
        a, b = tile(source)
        x, y = tile(dest)
        p = smooth(amount * 1.27 - dest / 740)
        image.paste(
            piece(source, 42),
            (66 + mix(42 * a, 42 * x, p), 238 + mix(42 * b, 42 * y, p)),
        )


def card(d, x, y, w, h, color=LINE, fill="#112932"):
    d.rounded_rectangle(
        (x, y, x + w, y + h), radius=14, outline=color, fill=fill, width=2
    )


def bar_vector(d, x, y, width, values, amount=1):
    spacing = width / len(values)
    limit = max(abs(n) for n in values)
    for i, v in enumerate(values):
        height = 3 + round(34 * abs(v / limit) * smooth(amount * 2 - i / len(values)))
        xx = round(x + i * spacing)
        d.rounded_rectangle(
            (xx, y - height, round(xx + spacing - 4), y + height),
            3,
            MINT if v > 0 else GOLD,
        )


def highlight(d, x, y, w, color=GOLD):
    d.rectangle((x - 2, y - 2, x + w + 2, y + w + 2), outline="#08141B", width=7)
    d.rectangle((x - 2, y - 2, x + w + 2, y + w + 2), outline=color, width=4)


def opening(im, d, scene, k, p):
    if scene == "hook":
        amount = 0 if k == 0 else smooth((p - 0.15) * 1.6) if k == 1 else 1
        shuffle(im, amount)
        if k == 0 and p > 0.42:
            for x, y in [(251, 458), (538, 498), (432, 711)]:
                r = round(58 * smooth((p - 0.42) * 4))
                d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD, width=4)
        elif k == 1 and p < 0.2:
            grid(d, 66, 238, 42, p * 6)
        text(
            d,
            360,
            895,
            ["원본 사진", "196개 조각의 자리 바꾸기", "같은 픽셀  ·  달라진 배열"][k],
            31,
            GOLD,
        )
        return
    shuffle(im, 1 - smooth(p * 3.2) if k == 0 else 0)
    if k or p > 0.30:
        grid(d, 66, 238, 42, 1 if k else (p - 0.30) * 1.6)
    if k == 1:
        x, y = tile(EYE)
        highlight(d, 66 + x * 42, 238 + y * 42, 42)
        size = mix(42, 176, smooth(p * 2))
        left = mix(66 + x * 42, 438, smooth(p * 2))
        top = mix(238 + y * 42, 590, smooth(p * 2))
        im.paste(piece(EYE, size), (left, top))
        highlight(d, left, top, size)
    elif k == 2:
        count = min(14, 1 + int(14 * smooth(p * 1.5)))
        for j in range(count):
            d.rectangle((66 + 42 * j, 238, 107 + 42 * j, 279), outline=GOLD, width=4)
            d.rectangle((66, 238 + 42 * j, 107, 279 + 42 * j), outline=GOLD, width=4)
    text(
        d,
        360,
        898,
        ["입력  224 × 224 px", "패치 하나  16 × 16 px", "14행 × 14열 = 196개"][k],
        34,
        MINT,
    )


def projection(im, d, k, p):
    im.paste(mosaic(336), (45, 245))
    x, y = tile(EYE)
    highlight(d, 45 + 24 * x, 245 + 24 * y, 24)
    for yy, yy2 in ((245 + 24 * y, 316), (245 + 24 * y + 24, 508)):
        d.line((45 + 24 * x + 24, yy, 471, yy2), GOLD, width=2)
    size = mix(24, 192, smooth(p * 2.3)) if k == 0 else 192
    im.paste(piece(EYE, size), (567 - size // 2, 412 - size // 2))
    highlight(d, 567 - size // 2, 412 - size // 2, size)
    text(d, 566, 554, "16 × 16", 25, GOLD, latin=True)
    if k == 0:
        text(d, 360, 735, "눈의 일부를 담은 패치", 34)
        return
    text(d, 45, 653, "픽셀의 세 가지 색", 26, MUTED, "lm")
    values = np.asarray(piece(EYE, 16)).reshape(-1, 3)
    for i in range(30):
        left = 46 + i * 21
        for j, color in enumerate([(255, 105, 103), (117, 231, 185), (130, 181, 255)]):
            v = values[i, j] / 255
            factor = smooth(p * 2 - i / 30) if k == 1 else 1
            d.rectangle(
                (left, 690 + j * 17, left + 17, 703 + j * 17),
                fill=tuple(int(ch * (0.22 + 0.78 * v) * factor) for ch in color),
            )
    if k == 1:
        text(d, 360, 848, "16 × 16 × 3 = 768개 값", 34, MINT)
        return
    text(d, 360, 790, "같은 선형 변환", 26, MUTED)
    bar_vector(d, 48, 864, 624, DATA["embedding"], p if k == 2 else 1)
    text(d, 360, 937, "패치 토큰  ·  768개 성분 중 16개", 26, MINT)


def position(im, d, k, p):
    im.paste(mosaic(406), (157, 230))
    grid(d, 157, 230, 29)
    start, end = tile(EYE), tile(MOVED)
    amount = smooth((p - 0.32) * 2) if k == 0 else 0 if k == 1 else smooth(p * 1.8)
    x = 157 + mix(start[0] * 29, end[0] * 29, amount)
    y = 230 + mix(start[1] * 29, end[1] * 29, amount)
    if amount:
        d.rectangle((273, 375, 301, 403), fill=BG)
    im.paste(piece(EYE, 29), (x, y))
    highlight(d, x, y, 29)
    text(
        d,
        360,
        688,
        "같은 패치  ·  다른 위치" if k != 1 else "패치의 특징에 위치를 더합니다",
        27,
        GOLD,
    )
    for j, (label, arr) in enumerate(
        (
            ("패치 특징", DATA["embedding"]),
            ("위치 값", DATA["moved_position"] if amount > 0.5 else DATA["position"]),
        )
    ):
        if j and k == 0:
            break
        text(d, 49, 771 + 109 * j, label, 26, INK, "lm")
        bar_vector(d, 220, 771 + 109 * j, 446, arr, p if k == 1 and j else 1)
    if k:
        text(d, 116, 823, "+", 28, MINT)
        text(d, 360, 954, "각 벡터의 앞 16개 성분  ·  행별 상대 크기", 21, MUTED)


def cls(im, d, k, p):
    text(d, 360, 251, "분류 토큰 1개 + 패치 토큰 196개", 29, MINT)
    for j, i in enumerate([None, 74, 80, 147, 168]):
        y = 355 + 118 * j
        if i is None:
            card(d, 64, y - 44, 592, 88, GOLD)
            text(d, 131, y, "[CLS]", 29, GOLD, latin=True)
            text(d, 424, y, "학습된 시작 벡터" if k < 2 else "어떤 정보를 모을까?", 29)
        else:
            im.paste(piece(i, 74), (94, y - 37))
            bar_vector(
                d, 213, y, 413, DATA["example_tokens"][j - 1], p * 2 if k == 0 else 1
            )
            if k == 2:
                amount = smooth(1.45 * p - 0.1 * j)
                d.line((64, y, 38, y, 38, mix(y, 355, amount)), MINT, 3)
                d.ellipse(
                    (32, mix(y, 355, amount) - 6, 44, mix(y, 355, amount) + 6),
                    fill=MINT,
                )
    text(d, 360, 935, "패치 4개만 표시  ·  전체 토큰 197개", 24, MUTED)


def attention(im, d, k, p):
    text(d, 360, 235, "한 토큰이 정보를 모으는 과정", 27, MUTED)
    card(d, 226, 296, 268, 90, GOLD)
    text(d, 360, 341, "분류 토큰의 질의", 28, GOLD)
    colors = [MINT, BLUE, GOLD]
    for j, (i, weight) in enumerate(zip((74, 80, 147), (0.5, 0.3, 0.2))):
        x = 141 + 219 * j
        amt = smooth(p * 1.6 - 0.18 * j) if k == 0 else 1
        d.line((360, 386, mix(360, x, amt), mix(386, 516, amt)), colors[j], 3)
        im.paste(piece(i, 114), (x - 57, 517))
        highlight(d, x - 57, 517, 114, colors[j])
        card(d, x - 57, 445, 114, 50, colors[j], BG)
        text(
            d,
            x,
            470,
            ["키 ①", "키 ②", "키 ③"][j] if k < 2 else f"{weight:.0%}",
            27,
            colors[j],
        )
        text(d, x, 672, "값 벡터", 24, MUTED)
        if k >= 2:
            dist = smooth(p * 1.7) if k == 2 else 1
            d.line(
                (x, 700, mix(x, 360, dist), mix(700, 804, dist)),
                colors[j],
                round(22 * weight),
            )
            t = (p * 2) % 1
            u, v = mix(x, 360, t), mix(700, 804, t)
            if t < dist:
                d.ellipse((u - 7, v - 7, u + 7, v + 7), fill=INK)
    if k >= 2:
        card(d, 160, 804, 400, 86, MINT)
        text(
            d,
            360,
            846,
            [
                "소프트맥스  ·  합계 100%",
                "첫 번째 값에 0.5를 곱함",
                "비율대로 섞은 정보",
            ][k - 2],
            28,
        )
    else:
        text(
            d,
            360,
            800,
            "질의와 키의 유사도 → 점수" if k else "각 패치에서 무엇을 가져올까?",
            30,
            MINT,
        )
    text(d, 360, 946, "원리 설명용 예시  ·  세 항목으로 단순화", 22, MUTED)


@cache
def heatmap(layer):
    arr = np.asarray(DATA["attention"][str(layer)]).reshape(14, 14)
    ratio = np.sqrt(arr / arr.max())[:, :, None]
    colors = np.array([10, 26, 37]) + ratio * np.array([234, 187, 91])
    return Image.fromarray(colors.astype("uint8")).resize(
        (294, 294), Image.Resampling.NEAREST
    )


def layers(im, d, k, p):
    index = min(2, k)
    layer = [1, 6, 12][index]
    im.paste(mosaic(294), (48, 319))
    im.paste(heatmap(layer), (378, 319))
    values = DATA["attention"][str(layer)]
    x, y = tile(int(np.argmax(values)))
    if p > 0.4 or k == 3:
        for offset in (48, 378):
            highlight(d, offset + 21 * x, 319 + 21 * y, 21, MINT)
    text(d, 195, 268, "입력 사진", 28)
    text(d, 525, 268, f"{layer}층의 가중치", 28, GOLD)
    text(d, 360, 667, "분류 토큰이 각 패치에 준 가중치", 29)
    text(d, 360, 716, "12개 헤드 평균  ·  각 층에서 가장 큰 값을 밝게 표시", 21, MUTED)
    for i in range(12):
        left = 48 + 53 * i
        color = GOLD if i + 1 == layer else MINT if i < layer else LINE
        d.rounded_rectangle((left, 790, left + 40, 828), 7, fill=color)
        if i + 1 in (1, 6, 12):
            text(d, left + 20, 862, str(i + 1), 23, color)
    text(
        d,
        360,
        929,
        "셀프 어텐션  →  신경망  →  다음 층"
        if k < 3
        else "민트색 테두리  ·  가중치가 가장 큰 패치",
        26,
        MINT,
    )


def result(im, d, scene, k, p):
    if scene == "predict":
        im.paste(mosaic(336), (192, 217))
        if k == 0:
            card(d, 171, 611, 378, 88, GOLD)
            text(d, 360, 655, "[CLS]   분류 토큰", 32, GOLD)
            d.line((360, 700, 360, mix(700, 780, smooth(p * 2))), MINT, 4)
            card(d, 171, 782, 378, 88, MINT)
            text(d, 360, 826, "학습한 분류기", 32, MINT)
            return
        text(d, 360, 604, "분류 토큰 → 분류기 → 1,000개 점수", 28, MINT)
        for j, (name, key) in enumerate(
            [
                ("이집트고양이", "Egyptian cat"),
                ("줄무늬고양이", "tabby"),
                ("호랑이무늬 고양이", "tiger cat"),
            ]
        ):
            v = DATA["original"][key]
            y = 687 + j * 82
            text(d, 47, y, name, 24, INK, "lm")
            d.line((260, y, 545, y), LINE, 14)
            d.line(
                (
                    260,
                    y,
                    260 + round(285 * v * smooth((p * 1.6 - j * 0.1) if k == 1 else 1)),
                    y,
                ),
                MINT,
                14,
            )
            text(d, 670, y, f"{v:.1%}", 28, MINT, "rm", latin=True)
        text(d, 360, 944, "실제 모델의 상위 세 분류 확률", 24, MUTED)
    else:
        if k == 3:
            im.paste(mosaic(420), (150, 239))
            grid(d, 150, 239, 30, 1 - smooth((p - 0.5) * 2))
            for j, label in enumerate(["패치와 위치", "관계 학습", "사진 분류"]):
                x = 45 + j * 216
                color = MINT if p > j * 0.29 else MUTED
                card(d, x, 741, 190, 92, color)
                text(d, x + 95, 787, label, 25, color)
                if j < 2:
                    text(d, x + 203, 787, "→", 22)
            text(d, 360, 919, "Vision Transformer", 32, GOLD, latin=True)
            return
        for j, tag in enumerate(("original", "shuffled")):
            x = 48 + 330 * j
            im.paste(mosaic(294, j == 1), (x, 310))
            if k == 2:
                original = EYE if p < 0.5 else 147
                a, b = tile(DATA["order"].index(original) if j else original)
                highlight(d, x + 21 * a, 310 + 21 * b, 21)
            text(d, x + 147, 260, ["원본", "자리 바꾸기"][j], 29)
            v = DATA[tag]["Egyptian cat"]
            active = k > 0 or j == 0
            color = MINT if not j else GOLD
            text(d, x + 147, 696, f"{v:.1%}" if active else "?", 57, color, latin=True)
            d.line((x, 766, x + 294, 766), LINE, 16)
            if active:
                d.line(
                    (
                        x,
                        766,
                        x + round(294 * v * (smooth(p * 2.4) if k == 1 and j else 1)),
                        766,
                    ),
                    color,
                    16,
                )
        text(d, 360, 840, "‘이집트고양이’에 준 확률", 30)
        text(
            d,
            360,
            916,
            "같은 모델  ·  같은 패치  ·  배열만 변경"
            if k < 3
            else "패치와 위치  →  관계 학습  →  분류",
            28,
            MINT,
        )


def frame(cue, t, duration):
    im = Image.new("RGB", (720, 1280), BG)
    d = ImageDraw.Draw(im)
    scene, k = cue["scene"], cue["index"]
    p = max(0, min(1, (t - cue["start"]) / (cue["end"] - cue["start"])))
    text(d, 46, 58, "VISION TRANSFORMER", 24, MINT, "lm", latin=True)
    text(d, 674, 58, "ViT-B/16", 24, MUTED, "rm", latin=True)
    d.line((46, 96, 674, 96), LINE, 2)
    text(d, 46, 154, cue["title"], 43, INK, "lm")
    if scene in ("hook", "patch"):
        opening(im, d, scene, k, p)
    elif scene in ("predict", "answer"):
        result(im, d, scene, k, p)
    else:
        {
            "project": projection,
            "position": position,
            "class": cls,
            "attention": attention,
            "layers": layers,
        }[scene](im, d, k, p)
    d.line((46, 993, 674, 993), LINE, 2)
    lines = []
    for word in cue["text"].split():
        if not lines or d.textlength(lines[-1] + " " + word, font=font(33)) > 626:
            lines.append(word)
        else:
            lines[-1] += " " + word
    assert len(lines) <= 4, cue
    for index, line in enumerate(lines):
        text(d, 46, 1040 + index * 47, line, 33, INK, "lm")
    d.line((46, 1230, 674, 1230), LINE, 5)
    d.line((46, 1230, mix(46, 674, t / duration), 1230), MINT, 5)
    return im


def render(work, output, ffmpeg):
    timeline = json.loads((work / "timeline.json").read_text("utf8"))
    duration = timeline[-1]["until"]
    output.mkdir(parents=True, exist_ok=True)
    with av.open(str(work / "silent.mp4"), "w") as video:
        stream = video.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = 720, 1280, "yuv420p"
        stream.options = {"crf": "18", "preset": "veryfast", "threads": "5"}
        cue_index = 0
        for n in range(math.ceil(duration * FPS)):
            t = n / FPS
            if t >= timeline[cue_index]["until"]:
                cue_index += 1
            im = frame(timeline[cue_index], t, duration)
            for packet in stream.encode(av.VideoFrame.from_image(im)):
                video.mux(packet)
        for packet in stream.encode():
            video.mux(packet)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-i",
            work / "silent.mp4",
            "-i",
            work / "voice.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            PROFILE["audioFilter"],
            "-ar",
            str(PROFILE["sampleRate"]),
            "-c:a",
            "aac",
            "-b:a",
            PROFILE["bitrate"],
            "-metadata:s:a:0",
            "language=kor",
            "-t",
            str(duration),
            "-movflags",
            "+faststart",
            output / "overview.mp4",
        ],
        check=True,
    )
    frame(timeline[0], 0.5, duration).save(output / "overview.preview.jpg", quality=91)
    for file in ("ko.vtt", "script.txt"):
        shutil.copyfile(work / file, output / file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    render(args.work, args.output, args.ffmpeg)
