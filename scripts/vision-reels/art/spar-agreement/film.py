"""AI Daily 81. Rebuild each scene from measured examples."""

import json
import math
import shutil
import subprocess
import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import av
import cv2 as cv
import numpy as np

from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "video-runtime" / HERE.name
OUT = ROOT / "ai-concepts/media/vision" / HERE.name
OUT.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(HERE.parent / "sensor-lab"))
import itertools

from ink import arrow, box, circle, glyph, lerp, line

cv.setNumThreads(1)
C = json.loads((WORK / "timeline.json").read_text("utf8"))
D = json.loads((WORK / "results.json").read_text("utf8"))
DATA = np.load(WORK / "measures.npz")
CASES = D["cases"]
assert D == json.loads((HERE / "probe.json").read_text("utf8"))
FPS = 24
END = C[-1]["until"]
BG = "#050a12"
W = "#f8faff"
A = "#5acfff"
T = "#48ebc1"
G = "#ffda73"
R = "#ff8063"
M = "#a7bacd"
EDGE = "#27394e"
DARK = "#0c1b2d"


def u(t, a, b):
    f = min(1, max(0, (t - a) / (b - a)))
    return f * f * (3 - 2 * f)


def txt(im, x, y, s, size=42, col=W, style="b", align="m", width=898, alpha=1):
    if alpha <= 0:
        return
    layer = glyph(str(s), int(size), col, style, int(width))
    x -= {"m": layer.width / 2, "l": 4, "r": layer.width - 4}[align]
    y -= layer.height / 2
    assert (
        x >= -4
        and y >= 0
        and x + layer.width <= im.width + 4
        and y + layer.height < im.height
    ), (s, x, y, layer.size)
    mask = (
        layer if alpha >= 1 else layer.getchannel("A").point(lambda v: round(v * alpha))
    )
    im.paste(layer, (round(x), round(y)), mask)


def head(im, t, a, b, at=None, color=A):
    k = 1 if at is None else u(t, at, at + 0.31)
    txt(im, 82, 248, a, 88, W, "b", "l", 889)
    txt(im, 82, 357 + 14 * (1 - k), b, 96, color, "b", "l", 889, k)


def roundbox(im, x, y, w, h, r, fill, edge=None, lw=2):
    ImageDraw.Draw(im).rounded_rectangle(
        (round(x), round(y), round(x + w), round(y + h)), r, fill, edge, lw
    )


def scene():
    yy, xx = np.mgrid[:1920, :1080].astype("float32")
    v = np.exp(-((xx - 510) ** 2 / 490**2 + (yy - 910) ** 2 / 670**2))[:, :, None]
    im = Image.fromarray(np.uint8([4, 8, 15] + v * [10, 20, 36]))
    for k, r in enumerate([6, 12, 7]):
        circle(im, 92 + k * 21, 110, r, A)
    txt(im, 157, 109, "AI DAILY", 36, W, "en", "l")
    txt(im, 969, 108, "23 DEC 2026     /     81", 30, M, "mb", "r")
    line(im, (82, 155), (970, 155), EDGE, 4)
    return im


BASE = scene()
# Reveal values in both the graphic and the subtitle at the spoken beat.
splits = {
    0: ("사과라고", 1.97),
    1: ("셋", 4.85),
    4: ("나머지", 13.35),
    5: ("동의한", 17.28),
    6: ("선을", 20.37),
    8: ("사람이", 25.57),
    10: ("선은", 32.43),
    12: ("세", 37.73),
    13: ("일치하는", 40.81),
    14: ("얼마나", 44.7),
    15: ("기준", 48.99),
    16: ("셋이", 53.03),
    17: ("둘로", 56.25),
    18: ("다른", 60.46),
    19: ("여전히", 64.16),
    21: ("다들", 69.68),
    22: ("각", 74.46),
    23: ("위험한", 80.8),
    24: ("네", 86.48),
    25: ("오답", 91.17),
    27: ("셋이", 97.97),
    28: ("누가", 102.69),
}


def caption(i, t):
    s = C[i]["text"]
    if i in splits:
        word, at = splits[i]
        split = s.index(" " + word)
        return s[:split] if t < at else s[split + 1 :]
    return s


def footer(im, t, i):
    q = C[i]
    s = caption(i, t)
    alpha = u(t, q["start"] - 0.12, q["start"] + 0.02) * (
        1 - u(t, q["end"] + 0.06, q["until"])
    )
    txt(im, 525, 1557, s, 52, W, "r", "m", 910, alpha)
    src = "SPAR    /    arXiv 2612.39637"
    badge = (
        "논문 보고값"
        if i in (24, 25)
        else "논문 원리"
        if i in (7, 8, 22, 23)
        else "가상 답변   ·   직접 계산"
    )
    txt(im, 82, 1739, src, 29, M, "r", "l", 585)
    txt(im, 967, 1739, badge, 29, M, "r", "r", 285)
    line(im, (82, 155), (82 + 888 * t / END, 155), A, 4)


def seconds(t):
    s, ms = divmod(round(t * 1000), 1000)
    return f"00:{s // 60:02}:{s % 60:02}.{ms:03}"


def write_captions():
    rows = ["WEBVTT", ""]
    for i, q in enumerate(C):
        times = [q["start"], q["end"]]
        if i in splits:
            times.insert(1, splits[i][1])
        for a, b in itertools.pairwise(times):
            assert a < b
            rows.extend([seconds(a) + " --> " + seconds(b), caption(i, a), ""])
    (OUT / "ko.vtt").write_text("\n".join(rows), encoding="utf8")
    shutil.copyfile(WORK / "script.txt", OUT / "script.txt")


@lru_cache(4)
def fruit(is_pear=True, red=False, long=False):
    # Surface of revolution. Lighting follows the analytic front normal.
    n = 640
    rng = np.random.default_rng(816)
    yy, xx = np.mgrid[:n, :n].astype(np.float32)
    x = (xx - 320) / 240
    if is_pear:
        y = (yy - 365) / 235

        def radius(t):
            return np.sqrt(np.maximum(0, 1 - t * t)) * (
                0.67 + 0.27 * t + 0.15 * np.tanh(3 * t)
            )

        color = np.float32([217, 223, 87])
    else:
        y = (yy - 367) / (237 if long else 204)

        def radius(t):
            return (
                np.power(np.maximum(0, 1 - np.abs(t) ** 2.35), 0.42)
                * (0.87 if long else 1.02)
                * (1 - 0.10 * t)
            )

        color = np.float32([232, 55, 47]) if red else np.float32([160, 222, 80])
    r = radius(y)
    slope = (radius(y + 0.002) - radius(y - 0.002)) / 0.004
    z = np.sqrt(np.maximum(0, r * r - x * x))
    nx = x
    ny = -slope * r
    nz = z
    scale = np.maximum(0.001, np.sqrt(nx * nx + ny * ny + nz * nz))
    nx = nx / scale
    ny = ny / scale
    nz = nz / scale
    lam = np.maximum(0, 0.77 * nz - 0.46 * nx - 0.46 * ny)
    rim = np.maximum(0, 0.84 * nx - 0.28 * nz - 0.18 * ny)
    spec = np.maximum(0, 0.891 * nz - 0.34 * nx - 0.30 * ny) ** 42
    noise = rng.normal(0, 3.8, y.shape)
    pores = cv.GaussianBlur((rng.random(y.shape) < 0.009).astype("f"), (7, 7), 0.94)
    light = 0.38 + 0.69 * lam + 0.55 * rim
    arr = light[..., None] * color
    arr += ((noise - 360 * pores) + spec * 64)[..., None]
    arr += np.exp(-((x - 0.38) ** 2 + (y - 0.38) ** 2) / 0.14)[..., None] * np.float32(
        [18, -27, -18]
    )
    mask = (abs(x) < r) & (abs(y) < 1)
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255))).convert("RGBA")
    im.putalpha(Image.fromarray(np.uint8(mask * 255)))
    draw = ImageDraw.Draw(im)
    stem = 137 if is_pear or long else 172
    draw.ellipse((292, stem - 9, 345, stem + 15), fill=(101, 79, 34))
    draw.line(
        [(318, stem), (327, 74), (354, 23)], fill=(120, 80, 42), width=20, joint="curve"
    )
    draw.line([(313, stem - 2), (322, 73), (351, 21)], fill=(210, 159, 82), width=6)
    for j in range(2):
        pts = [
            (323 - 171 * t, 88 - 43 * t + (-1 if j == 0 else 1) * np.sin(pi * t) * 38)
            for t in np.linspace(0, 1, 40)
        ]
        draw.polygon(pts, fill=(131, 192, 65) if not j else (71, 130, 43))
    draw.line([(323, 88), (152, 45)], fill=(205, 232, 111), width=4)
    return im


@lru_cache(128)
def icon(pear, red, long, w):
    return fruit(pear, red, long).resize((w, w), Image.Resampling.LANCZOS)


def show(im, x, y, w, pear=True, red=False, long=False):
    v = icon(pear, red, long, round(w))
    im.paste(v, (round(x - w * 0.5), round(y - w * 0.5)), v)


def label(im, y, s, c=M, sz=45, alpha=1):
    txt(im, 535, y, s, sz, c, alpha=alpha)


def prog(i, t):
    return u(t, C[i]["start"], C[i]["end"])


def at(i):
    return C[i]["start"]


def wave(im, x, y, r, t, c=A):
    circle(im, x, y, r + 13 + 7 * sin(t * 4), None, c, 3)


def graph(im, case, t, y=900, scale=1, level=2, active=1, hidden=False, correct=False):
    # One fixed focal node and the same three peers at every transition.
    row = CASES[case]
    pts = [
        (535 + x * scale, y + dy * scale)
        for x, dy in [(0, 24), (0, -298), (-319, 239), (319, 239)]
    ]
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    for m, (j, k) in enumerate(pairs):
        x1, y1 = pts[j]
        x2, y2 = pts[k]
        if level == 0 or (m >= 3 and level == 1):
            continue
        on = row["edges"][j][k] and not hidden
        if on:
            line(im, (x1, y1), (x2, y2), EDGE, 10)
            f = max(0, min(1, active * 1.35 - (m % 3) * 0.16))
            line(im, (x1, y1), (lerp(x1, x2, f), lerp(y1, y2, f)), T, round(11 * scale))
        else:
            for step in range(0, 20, 2):
                line(
                    im,
                    (lerp(x1, x2, step / 20), lerp(y1, y2, step / 20)),
                    (lerp(x1, x2, (step + 1) / 20), lerp(y1, y2, (step + 1) / 20)),
                    "#4e6277",
                    max(3, round(4 * scale)),
                )
    for m, (x, yy) in enumerate(pts):
        edge = G if m == 0 else A
        name = "기준" if not m else "동료 " + str(m)
        s = row["answers"][m] if not (hidden and m) else "?"
        if correct:
            edge = T if s == "배" else R
        circle(
            im,
            x,
            yy,
            109 * scale,
            "#132237" if m else "#35281b",
            edge,
            round(5 * scale),
        )
        txt(im, x, yy - 40 * scale, name, round(31 * scale), edge)
        txt(im, x, yy + 27 * scale, s, round(54 * scale), W)
    return pts


def split_plot(im, t, a, b):
    for j, case in enumerate((a, b)):
        yy = 677 + 491 * j
        graph(im, case, t, yy, 0.55)
        label(
            im, yy + 208, ["동료 3쌍 일치", "동료 0쌍 일치"][j], T if j == 0 else M, 39
        )


def content(im, t, i):
    if i < 3:
        head(im, t, "셋이 반대하면", "셋은 같은 답일까?")
        show(im, 533, 797, 478 + 22 * prog(0, t))
        if t > 1.93:
            roundbox(im, 310, 1077, 446, 101, 47, "#332721", G, 3)
            label(im, 1127, "기준 답    사과", G, 48)
        for j in range(3):
            if t >= 3.36 + j * 0.23:
                x = 249 + 285 * j
                roundbox(im, x - 117, 1254, 234, 129, 24, "#291d25", R, 3)
                txt(im, x, 1318, "반대" if t >= 4.78 else "?", 48, R)
    elif i in (3, 4):
        head(im, t, "기준 답은 사과", "셋 다 같은 답" if i == 3 else "셋 다 다른 답")
        graph(im, i - 3, t, level=0)
        label(im, 1391, "기준과 일치    0 / 3", G, 51)
    elif i in (5, 6, 17):
        head(im, t, "기준과는 불일치", "동료끼리는?" if i < 17 else "다른 두 이유")
        if i == 5:
            for j in (0, 1):
                label(im, 591 + 396 * j, "기준    사과", G, 47)
                for k, s in enumerate(CASES[j]["answers"][1:]):
                    x = 277 + k * 261
                    y = 754 + j * 396
                    circle(im, x, y, 95, DARK, A, 4)
                    txt(im, x, y, s, 56, W)
            label(im, 1382, "두 경우 모두 0 / 3", M, 49)
        else:
            split_plot(im, t, 0, 1)
    elif i in (7, 8, 9, 10, 11, 12, 13):
        if i < 9:
            head(im, t, "오답 위험을 가리는", "SPAR")
        elif i <= 10:
            head(im, t, "기준 답과", "세 답을 비교")
        else:
            head(im, t, "이번엔", "동료끼리 비교")
        case = 1 if i == 13 else 0
        pts = graph(
            im,
            case,
            t,
            level=0 if i < 9 else 1 if i <= 10 else 2,
            active=u(t, 35.3, 37.97),
        )
        if i < 9:
            wave(im, *pts[0], 109, t, G)
            label(im, 1390, "기준 답을 유지한 채 검토 순서 결정", M, 42)
        elif i <= 10:
            label(im, 1390, "기준과 일치    0 / 3", G, 55)
        elif t >= 37.6:
            label(
                im,
                1390,
                "동료끼리 일치    " + str(CASES[case]["peer"]) + " / 3",
                T if case == 0 else R,
                52,
            )
        else:
            label(im, 1390, "같은 답을 실선으로 연결", M, 42)
    elif i in (14, 15, 16):
        head(im, t, "혼자 다른 정도", "기준 답의 고립도")
        j = int(t >= 53.03)
        graph(im, j, t, 862, 0.82)
        label(im, 1215, "동료끼리 일치율  −  기준과 일치율", M, 45)
        x = CASES[j]
        s = f"{x['peer']} / 3   −   {x['focal']} / 3"
        if t >= 52.36:
            s += "   =   " + str(int(x["I"]))
        label(im, 1363, s, T, 64, alpha=u(t, 47.33, 48.06))
    elif i in (18, 19, 20, 21):
        head(
            im,
            t,
            "그런데 이번엔",
            "혼자 맞혔다"
            if i == 20
            else "모두 같은 오답"
            if i == 21
            else "기준만 배라면?",
        )
        k = 2 if i == 21 else 3
        graph(im, k, t, active=u(t, 58.4, 60.71), correct=i >= 20)
        if i == 18:
            label(im, 1392, "기준은 배   ·   동료는 사과", M, 47)
        if i == 19:
            label(im, 1392, "고립도    1 − 0  =  1", G, 58, alpha=u(t, 64.14, 64.36))
        if i == 20:
            label(im, 1392, "고립도 1    ·    정답", T, 54)
        if i == 21:
            label(im, 1392, "고립도 0    ·    오답", R, 54)
    elif i in (22, 23):
        head(im, t, "관계와 확신을", "함께 보는 이유")
        graph(im, 0, t, 768, 0.60)
        for j, title in enumerate(["답변 간 관계", "답변의 생성 확률"]):
            x = 312 + 444 * j
            roundbox(im, x - 197, 1021, 394, 111, 22, DARK, A, 3)
            txt(im, x, 1076, title, 43, A)
            if t >= 77.94:
                arrow(
                    im,
                    (x, 1150),
                    (
                        lerp(x, 532, u(t, 78.1, 79.21)),
                        lerp(1150, 1251, u(t, 78.1, 79.21)),
                    ),
                    T,
                    5,
                    16,
                )
        if t > 79.22:
            label(im, 1325, "오답 위험 추정", T, 63)
        if t > 80.83:
            label(im, 1421, "위험한 답부터 검토", G, 45)
    elif i in (24, 25):
        head(im, t, "모델과 데이터가", "모두 달라져도?")
        label(im, 566, "네 조건 평균   ·   AURC", M, 49)
        for j, (a, v, c) in enumerate(
            [("합의 엔트로피", 0.2234, M), ("SPAR", 0.2076, T)]
        ):
            y = 726 + 259 * j
            txt(im, 99, y, a, 49, W, align="l")
            txt(im, 963, y, f"{v:.4f}", 55, c, "mb", "r")
            roundbox(im, 100, y + 68, 863, 77, 13, DARK)
            roundbox(im, 100, y + 68, 863 * v / 0.25, 77, 13, c)
        label(im, 1307, "낮을수록 좋음", A, 52)
        label(im, 1413, "답변을 채택하는 비율에 따른 위험", M, 39)
    else:
        head(
            im, t, "기준에 반대해도", "서로 동의할까?" if i < 28 else "동료끼리도 확인"
        )
        if i < 28:
            split_plot(im, t, 0, 1)
        else:
            show(im, 539, 760, 423)
            graph(im, 0, t, 1202, 0.54, active=u(t, 101.82, 104.66))
            label(im, 1455, "고립도만으로 정답을 정할 수 없다", T, 40)


def frame(t):
    i = next((j for j, q in enumerate(C) if t < q["until"]), len(C) - 1)
    im = BASE.copy()
    content(im, t, i)
    footer(im, t, i)
    return im


def proof():
    board = Image.new("RGB", (6 * 179, 4 * 318))
    for j, t in enumerate(
        [
            2.4,
            5.1,
            8.3,
            10,
            13,
            17,
            21,
            26,
            33,
            38,
            41,
            49,
            52.74,
            54.2,
            62.65,
            66.9,
            70.65,
            76.3,
            82.62,
            86.13,
            93,
            97,
            101,
            105.3,
        ]
    ):
        board.paste(
            frame(t).resize((179, 318), Image.Resampling.LANCZOS),
            (j % 6 * 179, j // 6 * 318),
        )
    board.save(WORK / "proof.jpg", quality=95, subsampling=0)
    write_captions()
    for j in range(math.ceil(END * 4)):
        frame(j / 4)


def render():
    write_captions()
    silent = WORK / "silent.mp4"
    with av.open(str(silent), "w") as movie:
        stream = movie.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = 1080, 1920, "yuv420p"
        stream.options = {"crf": "16", "preset": "veryfast", "threads": "5", "g": "48"}
        for n in range(math.ceil(END * FPS)):
            im = frame(n / FPS)
            if n == 53:
                im.save(OUT / "overview.preview.jpg", quality=95)
            for p in stream.encode(av.VideoFrame.from_image(im)):
                movie.mux(p)
        for p in stream.encode():
            movie.mux(p)
    af = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))[
        "audioFilter"
    ]
    subprocess.run(
        [
            get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-i",
            silent,
            "-i",
            WORK / "voice.wav",
            "-i",
            OUT / "ko.vtt",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-c:v",
            "copy",
            "-af",
            af + ",aresample=48000,asetpts=N/SR/TB",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "144k",
            "-c:s",
            "mov_text",
            "-metadata:s:a:0",
            "language=kor",
            "-metadata:s:s:0",
            "language=kor",
            "-disposition:s:0",
            "0",
            "-movflags",
            "+faststart",
            OUT / "overview.mp4",
        ],
        check=True,
    )
    print(n + 1, END)


if __name__ == "__main__":
    {"proof": proof, "render": render}[sys.argv[1]]()
