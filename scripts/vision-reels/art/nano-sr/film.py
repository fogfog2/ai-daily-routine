"""AI Concepts 83. Rebuild each scene from measured examples."""

import json
import math
import shutil
import subprocess
import sys
from functools import lru_cache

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
A = "#56c8ff"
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


# Split at changes of emphasis. Units and answers arrive with the audio.
splits = {
    1: ("바로", 4.10),
    4: ("가느다란", 15.85),
    6: ("바이큐빅", 22.34),
    8: ("작은", 30.45),
    10: ("앞선", 38.53),
    11: ("NanoVSR", 44.28),
    12: ("숫자", 50.64),
    13: ("합성곱으로", 55.43),
    14: ("미래", 59.68),
    16: ("세", 68.47),
    17: ("필터", 73.52),
    18: ("마지막에", 78.13),
    22: ("PSNR", 92.38),
    23: ("34.46", 96.66),
    24: ("36.02", 101.21),
    25: ("36.30", 104.84),
    28: ("0.09", 115.41),
    29: ("두", 120.13),
    30: ("똑같은", 125.52),
    32: ("0.04", 132.94),
    35: ("초당", 144.31),
    37: ("가운데", 152.6),
    38: ("약", 157.50),
    39: ("먼저", 162.69),
    40: ("씨의", 168.24),
    41: ("그", 172.37),
    43: ("화면에", 178.91),
}


def caption(i, t):
    s = C[i]["text"]
    if i not in splits:
        return s
    word, at = splits[i]
    pos = s.index(" " + word)
    return s[:pos] if t < at else s[pos + 1 :]


def stage():
    y, x = np.ogrid[:1920, :1080]
    light = np.exp(-((x - 620) ** 2 / 660**2 + (y - 760) ** 2 / 820**2))
    base = Image.fromarray(np.uint8([5, 10, 19] + light[:, :, None] * [8, 20, 30]))
    for j in range(3):
        box(base, 74 + j * 19, 92 - j * 8, 10, 22 + j * 8, T)
    txt(base, 150, 97, "AI CONCEPTS", 35, W, "en", "l")
    txt(base, 1000, 97, "ON-DEVICE SR    /    83", 31, M, "mb", "r")
    line(base, (75, 154), (1005, 154), EDGE, 5)
    return base


BASE = stage()
RAW = {k: DATA[k] for k in DATA.files}


def delta(k, f):
    return CASES[k]["past"][f] - CASES[k]["reset"][f]


@lru_cache(100)
def pic(k, roi=False, error=False):
    arr = RAW[k]
    if error:
        v = np.abs(arr.astype(float) - RAW["gt"]).mean(2).clip(0, 16) / 16
        arr = np.uint8([6, 13, 31] + v[:, :, None] * [243, 199, 74])
    elif arr.ndim == 2:
        v = (arr / 0.60).clip(0, 1)
        arr = np.uint8([3, 6, 21] + v[:, :, None] * [69, 236, 194])
    if roi:
        a, b = (144, 304) if arr.shape[0] == 448 else (36, 76)
        arr = arr[a:b, a:b]
    return Image.fromarray(arr)


@lru_cache(100)
def tile(k, w, roi=False, error=False):
    src = pic(k, roi, error)
    return src.resize(
        (w, w),
        Image.Resampling.NEAREST
        if src.width <= 112 or error
        else Image.Resampling.BICUBIC,
    )


def mark(im, x, y, w, c=T):
    for i, j in itertools.product([0, 1], repeat=2):
        a, b = x + i * w, y + j * w
        for thick, color in [(11, "#152237"), (6, c)]:
            line(im, (a, b), (a + (1 - 2 * i) * w * 0.21, b), color, thick)
            line(im, (a, b), (a, b + (1 - 2 * j) * w * 0.21), color, thick)


def wipe(im, a, b, x, y, q):
    im.paste(a, (x, y))
    w = round(a.width * q)
    if w:
        im.paste(b.crop((0, 0, w, a.height)), (x, y))
    if 0 < w < a.width:
        line(im, (x + w, y), (x + w, y + a.height), T, 5)


def flow(im, p, q, t, col=T):
    arrow(im, p, q, col, 5, 22)
    z = (t * 0.62) % 1
    circle(im, lerp(p[0], q[0], z), lerp(p[1], q[1], z), 10, col)


def pair(im, t, k, err=0):
    for x, m, n in [(80, "reset", "기억 초기화"), (560, "past", "이전 7장 사용")]:
        name = k + "_" + m
        txt(im, x + 220, 542, n, 46, T if m == "past" else W)
        wipe(im, tile(name, 440, True), tile(name, 440, True, True), x, 607, err)
        txt(
            im,
            x + 220,
            1114,
            f"{CASES[k][m][1]:.3f} dB",
            56,
            T if m == "past" else W,
            "mb",
        )
    if err > 0:
        txt(im, 540, 1222, "절대 오차   ·   RGB 평균", 38, M)
        for j in range(17):
            c = tuple(np.uint8([6, 13, 31] + np.array([243, 199, 74]) * j / 16))
            box(im, 267 + 32 * j, 1278, 32, 30, c)
        txt(im, 235, 1294, "0", 31, M, "mb", "r")
        txt(im, 845, 1294, "16+", 31, G, "mb", "l")
        if t > 120.13:
            for x in [80, 560]:
                mark(im, x + 276, 607 + 25, 112, G)


def optical(im, t, i):
    if i < 3:
        head(im, t, "딸기 씨 끝까지", "살릴 수 있을까?", color=T)
        size = 888
        # Camera push on the reference, followed by a registered low-res wipe.
        z = 255 - 95 * u(t, 0, 2.05)
        crop = (224 - z / 2, 224 - z / 2, 224 + z / 2, 224 + z / 2)
        k = u(t, 2.4, 4.5)
        main = (
            pic("gt").resize((size, size), Image.Resampling.BICUBIC, box=crop)
            if t < 2.1
            else tile("gt", size, True)
        )
        wipe(im, main, tile("input", size, True), 96, 462, k)
        m = 888 / z
        mark(im, 540 + (268 - 224) * m - 61, 906 + (164 - 224) * m - 61, 122)
        txt(
            im,
            540,
            1416,
            "원본   /   딸기 씨 주변" if not k else "저해상 입력   /   4배 확대",
            42,
            W,
        )
    elif i < 7:
        head(
            im,
            t,
            "가로와 세로를",
            "각각 ¼로 줄이면" if i < 5 else "다시 4배로",
            color=T,
        )
        q = u(t, 13.48, 15.83)
        w = round(736 - 552 * q + 552 * u(t, 18.2, 20.3))
        x, y = 540 - w // 2, 895 - w // 2
        box(im, 172, 527, 736, 736, DARK, EDGE, 3)
        if 0 < q < 1:
            im.paste(pic("gt").resize((w, w)), (x, y))
        elif w == 736:
            if i < 5:
                im.paste(tile("gt", 736), (x, y))
            else:
                wipe(
                    im,
                    tile("input", 736),
                    tile("shift_bicubic", 736),
                    x,
                    y,
                    u(t, 21.9, 23.6),
                )
        else:
            im.paste(pic("input").resize((w, w), Image.Resampling.NEAREST), (x, y))
        if q == 0:
            mark(im, 172 + 736 * 144 / 448, 527 + 736 * 144 / 448, 736 * 160 / 448, T)
        elif q == 1 and w == 184:
            txt(im, 540, 690, "112 × 112", 54, T, "mb")
        txt(
            im,
            540,
            1370,
            ["원본  448 × 448", "축소 입력  112 × 112", "최근접 확대", "바이큐빅 보간"][
                i - 3
            ],
            50,
        )
    elif i < 11:
        head(im, t, "한 칸을 옮기면", "어디가 달라질까?", color=T)
        # Magnified fixed 10 × 10 LR patch across the upper tip.
        j = round(7 * u(t, 25.6, 32.95))
        z = RAW["shift_lr"][j, 36:46, 61:71]
        im.paste(
            Image.fromarray(z).resize((640, 640), Image.Resampling.NEAREST), (220, 575)
        )
        for h in range(11):
            line(im, (220 + 64 * h, 575), (220 + 64 * h, 1215), "#873a30", 2)
            line(im, (220, 575 + 64 * h), (860, 575 + 64 * h), "#873a30", 2)
        txt(im, 540, 496, "씨 끝 확대    /    입력 10 × 10칸", 39, M)
        for h in range(8):
            x = 259 + 80 * h
            circle(
                im, x, 1284, 20 if j == h else 12, T if j == h else M if h < j else EDGE
            )
        txt(
            im,
            540,
            1397,
            (
                "이전 7장   →   현재"
                if t < 30.45 or i == 10
                else "원본 1칸   =   입력 0.25칸"
            ),
            48,
            T,
        )
        if i == 10:
            w = int(540 * u(t, 38.53, 40.5))
            if w:
                line(im, (248, 1322), (248 + w, 1322), T, 5)
    elif i < 15:
        head(im, t, "이전 화면에서", "무엇을 남길까?", color=T)
        txt(im, 540, 488, "NanoVSR-226k-ONEWAY   /   2026", 40, A, "mb")
        im.paste(tile("input", 336), (601, 620))
        txt(im, 769, 563, "현재 입력", 40, W)
        wipe(
            im,
            Image.fromarray(RAW["shift_lr"][6]).resize((336, 336)),
            tile("shift_history", 336),
            143,
            620,
            u(t, 47.95, 50.68),
        )
        txt(im, 311, 563, "이전 상태" if t >= 47.95 else "이전 입력", 40, T)
        if i >= 13:
            flow(im, (311, 988), (480, 1060), t)
            flow(im, (769, 988), (600, 1060), t, A)
            txt(im, 540, 1062, "+", 68, W, "mb")
            txt(im, 540, 1140, "상태 + 현재 특징  →  합성곱", 42, W)
            if t >= 55.43:
                im.paste(tile("shift_current", 204), (182, 1204))
                flow(im, (414, 1304), (598, 1304), t)
                txt(im, 791, 1304, "다음 화면", 49, T)
        else:
            txt(im, 540, 1121, "112 × 112 × 32", 74, T, "mb")
            txt(im, 540, 1240, "기억에 쓰는 숫자 배열", 45)
        if t > 47.95:
            txt(im, 540, 1460, "청록 밝기   /   상태 32채널의 절댓값 평균", 30, M)

    elif i < 18:
        head(
            im,
            t,
            "학습한 세 갈래를",
            "필터 하나로" if t >= 73.52 else "어떻게 줄일까?",
            color=T,
        )
        txt(im, 540, 520, "특징을 처리하는 블록 하나   /   모식도", 39, M)
        q = u(t, 71.64, 73.53)
        for j in [0, 2, 1]:
            x = round(540 + (j - 1) * 312 * (1 - q))
            if q == 1 and j != 1:
                continue
            a, b = (540, 620), (x, 772)
            flow(im, a, b, t, M)
            flow(im, (x, 1005), (540, 1155), t, M)
            roundbox(im, x - 140, 784, 280, 208, 18, DARK, T if j == 1 else EDGE, 4)
            if q == 0 or q == 1:
                txt(
                    im,
                    x,
                    854,
                    ["3 × 3", "1 × 1", "입력 유지"][j] if not q else "3 × 3",
                    52,
                    T,
                )
                txt(im, x, 935, "+ 정규화" if not q else "병합 완료", 34, W)
        txt(im, 540, 1205, "합산 후 활성화" if q < 1 else "활성화", 46, W)
        txt(
            im,
            540,
            1360,
            "병합 전후 최대 차이  <  0.00001"
            if q == 1
            else "같은 입력   /   서로 다른 경로",
            43,
            G if q == 1 else M,
        )
        if q == 1:
            txt(im, 540, 1434, "단방향 출력의 직접 비교   ·   FP32", 32, M)
    elif i < 21:
        head(im, t, "픽셀을 재배열해", "두 번 확대", color=T)
        txt(im, 540, 520, "픽셀 셔플   /   채널을 위치로 옮기는 모식도", 36, M)
        q = u(t, 76, 79.05)
        for j, c in enumerate([A, T, G, R]):
            x = round(lerp(187 + j * 186, 366 + (j % 2) * 178, q))
            y = round(lerp(780, 680 + j // 2 * 178, q))
            box(im, x, y, 168, 168, c)
            txt(im, x + 84, y + 84, str(j + 1), 69, BG, "mb")
        txt(im, 540, 1112, "채널 4개" if q < 0.5 else "가로 2칸 × 세로 2칸", 47, W)
        for j, (x, v) in enumerate([(227, "112"), (540, "224"), (853, "448")]):
            if t >= [75, 80.8, 81.67][j]:
                txt(im, x, 1269, v, 75, T, "mb")
                if j:
                    flow(im, (x - 200, 1268), (x - 110, 1268), t, M)
        txt(
            im,
            540,
            1398,
            "한 변의 길이   /   px" if i < 20 else "최종 출력 = 쌍선형 확대 + 보정값",
            42,
            G,
        )
    elif i < 26:
        head(im, t, "화면 전체의", "픽셀 오차는?", color=T)
        name = ["bicubic", "reset", "past"][max(0, i - 23)]
        prev = ["bicubic", "bicubic", "reset"][max(0, i - 23)]
        wipe(
            im,
            tile("shift_" + prev, 508),
            tile("shift_" + name, 508),
            286,
            456,
            u(t, C[i]["start"], C[i]["start"] + 1.15),
        )
        txt(im, 540, 1027, "전체 448 × 448   /   PSNR이 높을수록 원본에 가까움", 35, M)
        for j, (key, label, color) in enumerate(
            zip(
                ["bicubic", "reset", "past"],
                ["바이큐빅", "기억 초기화", "이전 7장 사용"],
                [M, W, T],
            )
        ):
            y = 1125 + j * 118
            txt(im, 86, y, label, 44, color, "b", "l")
            at = splits[j + 23][1]
            line(im, (395, y), (663, y), EDGE, 4)
            if t >= at:
                v = CASES["shift"][key][0]
                circle(im, 395 + (v - 34) * 268 / 3, y, 13, color)
                txt(im, 988, y, f"{v:.2f} dB", 53, color, "mb", "r")
            elif j + 23 == i:
                txt(im, 988, y, "?", 53, color, "mb", "r")
        for x, v in [(395, 34), (663, 37)]:
            txt(im, x, 1421, str(v), 30, M, "mb")
    elif i < 30:
        head(im, t, "씨 주변만", "다시 재면?", color=T)
        if i <= 27:
            im.paste(tile("shift_past", 784), (148, 486))
            mark(im, 400, 738, 280)
            txt(im, 540, 1367, "중앙 160 × 160 px", 53, T)
        else:
            err = u(t, 118, 119.1)
            pair(im, t, "shift", err)
            if t >= 115.41:
                txt(im, 540, 1400, f"씨 주변  {delta('shift', 1):+.2f} dB", 58, T)
    elif i < 34:
        head(im, t, "같은 화면만", "반복한다면?", color=T)
        for h in range(8):
            x = 94 + h * 112
            im.paste(tile("input", 104), (x, 537))
            if t >= 123.7 + h * 0.53:
                line(im, (x, 655), (x + 101, 655), T if h < 7 else G, 7)
        txt(im, 540, 718, "정지한 7장   +   현재 1장", 40, M)
        for j, (x, key, label) in enumerate(
            [(85, False, "전체"), (565, True, "씨 주변")]
        ):
            im.paste(tile("still_past", 430, key), (x, 801))
            if not key:
                mark(im, x + 138, 939, 154)
            txt(im, x + 215, 1293, label, 42)
            if t >= [129.51, 132.94][j]:
                txt(
                    im,
                    x + 215,
                    1399,
                    f"{delta('still', j):+.2f} dB",
                    64,
                    T if not key else G,
                    "mb",
                )
        txt(im, 540, 1466, "기억 초기화 대비 PSNR 변화", 31, M)
    elif i < 39:
        head(im, t, "처리 속도와", "기다리는 시간", color=T)
        txt(im, 540, 511, "NanoVSR-226k   /   양방향", 46)
        q = u(t, 152.6, 155.42)
        for j in range(15):
            x = 95 + j * 60
            col = G if j == 7 else T if j < 7 or i < 37 or j <= 7 + q * 7 else EDGE
            im.paste(Image.fromarray(RAW["shift_lr"][j]).resize((54, 54)), (x, 633))
            box(im, x, 703, 53, 46, col)
        txt(im, 540, 814, "현재", 40, G)
        txt(im, 287, 814, "과거 7장", 41, T)
        txt(im, 793, 814, "미래 7장", 41, T)
        if i < 37:
            txt(im, 540, 956, "Jetson Orin NX   /   16 GB · 25 W", 40, M)
            if t >= 144.31:
                txt(im, 540, 1104, "43.86 FPS", 104, T, "mb")
            txt(im, 540, 1245, "입력 320 × 180   /   TensorRT FP16", 39, M)
            if i == 36:
                txt(im, 540, 1387, "15장 단위 처리량", 53, W)
        else:
            txt(im, 540, 977, "카메라가 초당 30장을 보낸다면", 44, M)
            if t >= 152.6:
                txt(im, 540, 1111, "7 ÷ 30 초", 70, W)
            if t >= 157.50:
                txt(im, 540, 1254, "≈ 233 ms", 100, T, "mb")
            txt(im, 540, 1400, "미래 입력 대기만 계산   /   추론 시간 제외", 38, M)
    else:
        head(im, t, "딸기 씨를 살린 건", "어떤 화면일까?", color=T)
        wipe(
            im,
            tile("shift_past", 720, True),
            tile("still_past", 720, True),
            180,
            458,
            u(t, 170.8, 172.3),
        )
        for j, (k, s, c) in enumerate(
            [("shift", "조금씩 이동", T), ("still", "같은 화면 반복", G)]
        ):
            y = 1265 + j * 98
            txt(im, 180, y, s, 46, W, "b", "l")
            if t >= [168.24, 172.37][j]:
                txt(im, 903, y, f"{delta(k, 1):+.2f} dB", 57, c, "mb", "r")
        txt(im, 540, 1458, "씨 주변 PSNR 변화   /   단방향 · 초기화 대비", 34, M)


def frame(t):
    im = BASE.copy()
    i = next((j for j, q in enumerate(C) if t < q["until"]), len(C) - 1)
    q = C[i]
    optical(im, t, i)
    text = caption(i, t)
    rows = [text]
    if len(text) > 21:
        breaks = [
            j
            for j, v in enumerate(text)
            if v == " " and not text[j + 1 :].startswith("dB")
        ]
        z = (
            text.index(" 일곱")
            if text.startswith("가운데 화면 뒤로")
            else min(breaks, key=lambda j: abs(len(text) / 2 - j))
        )
        rows = [text[:z], text[z + 1 :]]
    alpha = u(t, q["start"] - 0.1, q["start"] + 0.04) * (
        1 - u(t, q["end"] + 0.055, q["until"])
    )
    for j, s in enumerate(rows):
        txt(
            im,
            540,
            1590 + (j - (len(rows) - 1) / 2) * 76,
            s,
            55,
            W,
            "r",
            "m",
            925,
            alpha,
        )
    badge = (
        "USDA ARS   /   Scott Bauer"
        if i < 7
        else "사진 1장   ·   합성 이동"
        if i < 11
        else "NanoVSR   /   공식 구현"
        if i <= 20
        else "직접 실험   ·   CPU FP32"
        if i < 34
        else "논문 표 2   ·   처리량"
        if i < 37
        else "30 fps   ·   계산 예시"
        if i < 39
        else "사진 1장   ·   직접 실험"
    )
    line(im, (74, 1728), (1006, 1728), EDGE, 3)
    txt(im, 76, 1797, badge, 32, M, "r", "l", 657)
    txt(im, 1005, 1797, f"{q['scene'] + 1:02} / 10", 34, M, "mb", "r")
    line(im, (75, 154), (75 + 930 * t / END, 154), T, 5)
    return im


def proof():
    write_captions()
    for n, times in enumerate(
        [
            [1.4, 6, 12, 16, 24, 29, 39, 50, 60, 68, 74, 78, 82, 85, 94],
            [97, 102, 106, 111, 116, 122, 130, 134, 145, 149, 153, 159, 166, 174, 180],
        ]
    ):
        page = Image.new("RGB", (5 * 216, 3 * 384))
        for j, t in enumerate(times):
            page.paste(
                frame(t).resize((216, 384), Image.Resampling.LANCZOS),
                (j % 5 * 216, j // 5 * 384),
            )
        page.save(WORK / f"proof{n}.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    {"proof": proof, "render": render}[sys.argv[1]]()
