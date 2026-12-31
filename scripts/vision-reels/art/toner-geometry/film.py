"""AI Daily 82. Rebuild each scene from measured examples."""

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
    txt(im, 969, 108, "29 DEC 2026     /     82", 30, M, "mb", "r")
    line(im, (82, 155), (970, 155), EDGE, 4)
    return im


BASE = scene()
# Reveal values in both the graphic and the subtitle at the spoken beat.
splits = {
    0: ("네", 1.52),
    2: ("배우는", 6.41),
    4: ("세로축에는", 12.85),
    5: ("마이너스", 16.42),
    9: ("큰", 27.98),
    10: ("16입니다.", 32.31),
    12: ("어느", 35.92),
    13: ("앞뒤에", 40.83),
    14: ("강하게", 45.12),
    16: ("되찾도록", 52.03),
    17: ("두", 56.03),
    18: ("두", 59.95),
    19: ("색 출력은", 63.67),
    20: ("약", 68.03),
    21: ("같아지진", 71.2),
    23: ("평균을", 76.22),
    24: ("보정한", 79.3),
    25: ("목표까지의", 83.74),
    27: ("줄어들", 91.72),
    28: ("걸린", 95.13),
    30: ("한", 102.07),
    31: ("실제", 106.37),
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
    src = "Toner    /    arXiv 2612.47176"
    badge = (
        "논문 보고값"
        if i in (26, 27, 28)
        else "논문 원리"
        if i in (13, 14, 15)
        else "합성 실험   ·   사과 4개"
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


def space(im, t, m, real=True):
    x, y = 527, 930
    for k in range(-4, 5):
        line(im, (x + 87 * k, y - 322), (x + 87 * k, y + 322), EDGE, 2)
    for k in range(-3, 4):
        line(im, (119, y + k * 87), (943, y + k * 87), EDGE, 2)
    arrow(im, (96, y), (978, y), R, 4, 18)
    arrow(im, (x, 1287), (x, 535), T, 4, 18)
    txt(im, 605, 532, "둥근 정도", 32, T, align="l")
    txt(im, 956, 1215, "붉은 정도", 32, R, align="r")
    for k in (-4, -1, 1, 4):
        txt(im, x + 87 * k, y + 33, ("+" if k > 0 else "") + str(k), 27, M, "mb")
    corners = [(x + a * m * 87, y - b * 87) for a, b in D["target"]]
    for a, b in [(0, 1), (0, 2), (1, 3), (2, 3)]:
        line(im, corners[a], corners[b], "#437292", 3)
    for (a, b), (cx, cy) in zip(D["target"], corners):
        if real:
            show(im, cx, cy, 115, False, a > 0, b < 0)
        else:
            circle(im, cx, cy, 18, A, BG, 3)
    if t > 18.91:
        wave(im, *corners[0], 56, t, W)


def bar(im, y, lab, val, maxv, c, disp, f=1.0):
    txt(im, 109, y, lab, 46, W, align="l")
    txt(im, 950, y, disp, 55, c, "mb", "r", 500, alpha=f)
    roundbox(im, 109, y + 54, 842, 62, 11, "#192f43")
    if f > 0.1:
        roundbox(im, 109, y + 54, max(5, 842 * val / maxv), 62, 11, c)


def dashed(im, x, y, p, q, c):
    for i in range(0, 24, 2):
        line(
            im,
            (lerp(x, p, i / 24), lerp(y, q, i / 24)),
            (lerp(x, p, (i + 1) / 24), lerp(y, q, (i + 1) / 24)),
            c,
            3,
        )


def content(im, t, i):
    base, off, on = CASES[0], CASES[4], CASES[5]
    if i < 3:
        head(im, t, "색 점수만 4배면", "학습도 달라질까?")
        show(im, 527, 832, 544 + 29 * prog(0, t), False, True)
        f = u(t, 1.44, 2.42)
        for j, (s, c) in enumerate([("색", R), ("모양", T)]):
            y = 1218 + j * 137
            txt(im, 126, y, s, 46, c, align="l")
            for k in range(4):
                col = c if k == 0 or (not j and k < 0.5 + 3.5 * f) else EDGE
                roundbox(im, 278 + 139 * k, y - 26, 128, 52, 11, col)
            txt(
                im,
                925,
                y,
                "4" if f == 1 and j == 0 else "1" if j or f == 0 else "",
                64,
                c,
                "mb",
            )
    elif i < 9:
        if i < 5:
            head(im, t, "사과 네 개를", "두 축에 놓으면")
        elif i < 8:
            head(im, t, "색을 나타내는", "가로축만 4배" if i >= 6 else "점수는 ±1")
        else:
            head(im, t, "입력에 맞춘 보정", "Toner", 24.58)
        f = u(t, 19.44, 21.91)
        space(im, t, 1 + 3 * f)
        label(
            im, 1394, "가상 사과   /   특징 2개" if i < 6 else "모양 점수는 고정", M, 45
        )
    elif i <= 12:
        head(im, t, "어느 쪽 값이", "더 클까?")
        for j in range(4):
            x = 212 + 213 * j
            a, b = on["x"][j]
            show(im, x, 618, 158, False, a > 0, b < 0)
            txt(im, x, 786, f"{a:+.0f}", 53, R, "mb")
            txt(im, x, 898, f"{b:+.0f}", 53, T, "mb")
        line(im, (103, 972), (958, 972), EDGE, 3)
        if i >= 10:
            bar(im, 1066, "색의 제곱 평균", 16, 16, R, "16", u(t, 32.22, 32.55))
        if i >= 11:
            bar(im, 1314, "모양의 제곱 평균", 1, 16, T, "1", u(t, 33.56, 33.92))
    elif i < 16:
        head(im, t, "학습 방향을", "두 번 보정")
        for j, (lab, v, c) in enumerate(
            [
                ("입력 통계로 보정", "지수 0.5", R),
                ("방향 정리", "직교화", A),
                ("출력 쪽에서 보정", "지수 0.125", T),
            ]
        ):
            y = 645 + j * 321
            mode = 1 if i == 13 else 0 if i == 14 else 2
            col = c if mode == j else M
            roundbox(
                im, 143, y - 106, 783, 216, 30, "#0e2337", col, 5 if mode == j else 2
            )
            label(im, y - 28, lab, col, 56)
            label(im, y + 54, v, W, 37)
            if j < 2:
                arrow(im, (536, y + 125), (536, y + 194), col, 5, 19)
        circle(im, 922, 548 + 817 * u(t, 38.72, 48.64), 12, G)
    elif i in (16, 17):
        head(im, t, "원래 점수를", "한 번에 되찾을까?")
        show(im, 532, 753, 407, False, True)
        label(im, 1087, "입력    ( 4,  1 )", R, 59)
        arrow(im, (532, 1177), (532, 1253), M, 6, 21)
        label(im, 1357, "목표    ( 1,  1 )", T, 65)
    elif i <= 21:
        row = base if i == 18 else off if i == 19 else on
        head(
            im,
            t,
            "학습 한 번 뒤",
            [
                "단위가 같을 때",
                "색 4배  ·  보정 끔",
                "색 4배  ·  보정 켬",
                "비율은 여전히 달라",
            ][i - 18],
        )
        show(im, 532, 642, 296, False, True)
        for j, (lab, c) in enumerate([("색 출력", R), ("모양 출력", T)]):
            num = row["prediction"][0][j]
            bar(im, 843 + 221 * j, lab, num, 0.50, c, f"{num:.4f}")
        tt = 59.88 if i == 18 else 64.63 if i == 19 else 68.05
        label(
            im,
            1370,
            f"색 ÷ 모양    {row['response']:.2f}배",
            G,
            59,
            u(t, tt, tt + 0.26),
        )
    elif i < 26:
        head(im, t, "실제 목표에는", "더 가까워졌을까?")
        x0 = 236
        y0 = 1199
        for k in range(5):
            x = x0 + k * 151
            y = y0 - k * 151
            line(im, (x, 595), (x, y0), EDGE, 2)
            line(im, (x0, y), (840, y), EDGE, 2)
        arrow(im, (x0, y0), (979, y0), M, 4)
        arrow(im, (x0, y0), (x0, 497), M, 4)
        txt(im, 222, 519, "모양", 42, T, align="l")
        txt(im, 966, 1256, "색", 42, R)
        circle(im, 840, 595, 17, W)
        txt(im, 858, 527, "목표 (1, 1)", 41, W)
        for j, (name, row, col) in enumerate([("끔", off, A), ("켬", on, G)]):
            a, b = row["prediction"][0]
            xx = x0 + a * 604
            yy = y0 - b * 604
            dashed(im, xx, yy, 840, 595, col)
            circle(im, xx, yy, 18, col)
            txt(im, xx, yy - 63, name, 37, col)
            if i >= 24:
                txt(im, 352 + 392 * j, 1395, name + f"   {row['loss']:.3f}", 50, col)
        if i < 24:
            label(im, 1381, "목표까지의 제곱 오차 비교", M, 46)
        else:
            label(im, 1294, "평균 제곱 오차", M, 38)
    elif i < 29:
        head(im, t, "토큰 절감과", "걸린 시간")
        label(im, 554, "Marin 1.2B    /    배치 4M", M, 42)
        label(im, 736, "목표 손실까지 필요한 토큰", W, 45)
        if i >= 27:
            label(im, 870, "13.0% 절감 추정", T, 72)
        line(im, (114, 992), (950, 992), EDGE, 3)
        label(im, 1100, "같은 24.16B 토큰 학습", W, 48)
        if i >= 28:
            label(im, 1241, "15시간 53분  →  16시간 10분", G, 54)
            label(im, 1372, "실측 시간   +1.8%", M, 44)
    else:
        head(im, t, "같은 사과라도", "학습 결과는 달라진다", 99.58)
        show(im, 533, 786, 456, False, True)
        label(im, 1153, "보정 전 4.02배    →    보정 후 2.79배", A, 50)
        if i >= 31:
            label(
                im, 1352, "비율과 오차를 함께 확인", G, 58, alpha=u(t, 105.03, 105.52)
            )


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
            1.62,
            4.31,
            8.94,
            16.61,
            20.32,
            22.98,
            25.63,
            30.45,
            33.14,
            35.21,
            41.14,
            45.19,
            48.33,
            56.31,
            60.64,
            66.25,
            69.15,
            73.44,
            81.31,
            86.21,
            93.23,
            96.35,
            103.24,
            109.23,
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
            if n == 34:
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
