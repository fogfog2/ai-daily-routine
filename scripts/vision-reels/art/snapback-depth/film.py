"""AI Daily 79. Orthographic depth layers and one controlled eight-pixel experiment."""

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
from citrus import fruit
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
TRUE = DATA["truth"]
BLUR, LEFT2, LEFT, MATCH, SHIFT, RIGHT2 = DATA["predictions"]
CASES = D["cases"]
O = "#ffac39"
FOCUS = D["focus"]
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
    txt(im, 969, 108, "29 DEC 2026     /     79", 30, M, "mb", "r")
    line(im, (82, 155), (970, 155), EDGE, 4)
    return im


BASE = scene()
# Reveal values in both the graphic and the subtitle at the spoken beat.
splits = {
    1: ("껍질에서", 3.48),
    2: ("왜", 6.53),
    3: ("뒤쪽", 10.85),
    4: ("여덟", 15.15),
    5: ("나머지는", 18.02),
    6: ("계산하면", 20.99),
    7: ("벽이", 25.12),
    8: ("52센티미터가", 28.13),
    11: ("SnapBack입니다.", 35.14),
    12: ("별도의", 38.28),
    13: ("물체의", 43.21),
    14: ("값을", 47.81),
    15: ("원래", 50.55),
    16: ("간단한", 54.02),
    17: ("4센티미터입니다.", 57.96),
    18: ("앞뒤를", 61.82),
    19: ("오차가", 64.47),
    20: ("한", 67.32),
    21: ("한", 70.31),
    22: ("여덟", 74.68),
    25: ("점수로", 84.40),
    26: ("6.5점에서", 87.70),
    27: ("허공에", 93.83),
    28: ("벽에", 97.55),
    29: ("오렌지", 100.02),
    30: ("제자리에", 103.26),
}


def caption(i, t):
    s = C[i]["text"]
    if i in (26, 22):
        mid, at = splits[i]
        first, second = s.split(" " + mid, 1)
        second = mid + second
        mark, ref = ("21.9점으로", 89.08) if i == 26 else ("5센티미터입니다.", 75.91)
        if t < at:
            return first
        if t < ref:
            return second.split(" " + mark)[0]
        return second[second.index(mark) :]
    if i in splits:
        word, at = splits[i]
        split = s.index(" " + word)
        if i in (8, 17):
            return s[:split] if t < at else s
        return s[:split] if t < at else s[split + 1 :]
    return s


def footer(im, t, i):
    q = C[i]
    s = caption(i, t)
    alpha = u(t, q["start"] - 0.12, q["start"] + 0.02) * (
        1 - u(t, q["end"] + 0.06, q["until"])
    )
    txt(im, 525, 1557, s, 52, W, "r", "m", 910, alpha)
    src = (
        "SnapBack   /   Ryu et al.   2026"
        if 11 <= i <= 15 or 24 <= i <= 26
        else "AI Daily    /    오렌지 단면"
    )
    badge = (
        "논문 원리 도식"
        if 11 <= i <= 15
        else "논문 보고값"
        if 24 <= i <= 26
        else "합성 실험   ·   8칸"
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
        if i in (26, 22):
            times.insert(2, 89.08 if i == 26 else 75.91)
        for a, b in itertools.pairwise(times):
            assert a < b
            rows.extend([seconds(a) + " --> " + seconds(b), caption(i, a), ""])
    (OUT / "ko.vtt").write_text("\n".join(rows), encoding="utf8")
    shutil.copyfile(WORK / "script.txt", OUT / "script.txt")


def signal(im, x, y, t, c=G, r=16):
    circle(im, x, y, r + 9, BG, c, 4)
    circle(im, x, y, r, c)
    circle(im, x, y, r + 21 + 6 * sin(t * 4), None, c, 3)


def words(im, y, pairs, sz=51, space=32):
    width = [glyph(str(s), sz, c, "b", 885).width for s, c in pairs]
    x = 540 - (sum(width) + space * (len(width) - 1)) / 2
    for (s, c), w in zip(pairs, width):
        txt(im, x + w / 2, y, s, sz, c)
        x += w + space


def point(x, y, z, yaw, pitch):
    # Rigid turn about y, followed by a small tilt. Both planes and all markers
    # share the transform. The vertical range exaggerates the surface relief.
    return (
        525 + x * cos(yaw) + z * sin(yaw),
        918 + y * cos(pitch) + (z * cos(yaw) - x * sin(yaw)) * sin(pitch),
    )


def warp(im, tile, pts):
    a = np.float32(pts)
    origin = np.floor(a.min(0)).astype(int) - 2
    size = np.ceil(a.max(0) - origin).astype(int) + 3
    mat = cv.getAffineTransform(
        np.float32([(0, 0), (tile.shape[1], 0), (tile.shape[1], tile.shape[0])]),
        np.float32(a[:3] - origin),
    )
    layer = Image.fromarray(cv.warpAffine(tile, mat, tuple(size)))
    im.paste(layer, tuple(origin), layer)


def model(im, yaw, t, depths=BLUR, focus=True, show8=False, marks=False):
    pitch = 0.24 * sin(yaw)

    def xyz(x, y, d):
        return point(x, y, (d - 60) * 14.5, yaw, pitch)

    dr = ImageDraw.Draw(im)

    def corners(x, r, d):
        return [
            xyz(x + a * r, b * r, d) for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]

    wall = corners(0, 376, 80)
    dr.polygon(wall, fill="#102d42", outline="#468aae", width=3)
    for i in range(-6, 7):
        line(im, xyz(-375, i * 56, 80), xyz(375, i * 56, 80), "#20465f", 2)
        line(im, xyz(i * 56, -375, 80), xyz(i * 56, 375, 80), "#20465f", 2)
        for j in range(-6, 7):
            circle(im, *xyz(i * 56, j * 56, 80), 2.6, "#6da7c8")
    # Thin edge of the illustration at the front reference plane.
    if yaw > 0.04:
        dr.polygon(
            [
                xyz(-80 + 308 * cos(k * pi / 96), 308 * sin(k * pi / 96), 40.6)
                for k in range(192)
            ],
            fill="#a84511",
        )
    warp(im, fruit(), corners(-80, 310, 40))
    if show8:
        for k in range(8):
            x = 228 + (k - 3.5) * 38
            dr.polygon(
                [
                    xyz(x + a * 19, 19 * b, TRUE[k])
                    for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ],
                fill="#ff961e" if k < 4 else "#3578a2",
                outline=W,
                width=2,
            )
    if yaw > 0.16:
        for k in [0, 1, 2, 3, 4, 5, 6, 7]:
            x = 228 + (k - 3.5) * 38
            if k in (2, 3, 4, 5):
                p = xyz(x, 0, depths[k])
                q = xyz(x, 0, TRUE[k])
                for j in range(0, 12, 2):
                    line(
                        im,
                        tuple(lerp(a, b, j / 12) for a, b in zip(p, q)),
                        tuple(lerp(a, b, (j + 1) / 12) for a, b in zip(p, q)),
                        M,
                        2,
                    )
            circle(im, *xyz(x, 0, depths[k]), 10, A if k >= 4 else W, BG, 3)
    x, y = xyz(209, 0, depths[FOCUS])
    if focus:
        signal(im, x, y, t, T if depths[3] == 40 else G, 14)
        if not show8:
            line(im, (x + 8, y - 42), (x + 36, y - 123), G, 3)
            txt(im, x + 37, y - 165, "껍질 끝" if yaw < 0.4 else "이 점", 37, G)
    if marks:
        for d, l, c in [(40, "오렌지", O), (80, "벽", A)]:
            x, _ = xyz(-80 if d == 40 else 0, 0, d)
            txt(im, x, 1376, l, 49, c)
    return x, y


def open_scene(im, t, i):
    q = u(t, 2.59, 5.08)
    yaw = 0.07 + 0.03 * sin(t * 1.6) + 1.08 * q
    head(im, t, "오렌지 끝의 점이", "왜 허공에 뜰까?")
    model(im, yaw, t, marks=t > 4.5)
    if t <= 4.5:
        txt(im, 540, 1390, "정면에서 본 단면" if t < 2.6 else "옆으로 돌려 보면", 43, M)
    if i == 2:
        txt(im, 540, 517, "오렌지와 벽 사이", 48, G, alpha=u(t, 5.4, 5.9))


def rail(im, y, offset=0, mark=True):
    for j in range(8):
        x = 146 + j * 110
        roundbox(
            im, x - 49, y - 42, 98, 84, 9, "#66340d" if j < 4 + offset else "#134564"
        )
        txt(im, x, y, str(j + 1), 38, O if j < 4 + offset else A, "mb")
    if mark:
        x = 531 + offset * 110
        line(im, (x, y - 66), (x, y + 66), W, 5)


def plot(
    im, t, pred, highlight=None, offset=0, focus=True, show_delta=False, ghost=False
):
    # The scale never changes between the reference and the controlled comparison.
    rail(im, 624, offset)
    txt(im, 308, 507, "오렌지", 41, O)
    txt(im, 774, 507, "벽", 41, A)
    for d, c in [(40, O), (80, A)]:
        y = 813 + (d - 40) * 9
        line(im, (78, y), (985, y), EDGE, 4)
        txt(im, 82, y - 55, f"{d} cm", 37, c, "mb", "l")
    for j, (v, d) in enumerate(zip(pred, TRUE)):
        x = 146 + 110 * j
        y = 813 + (v - 40) * 9
        ref = 813 + (d - 40) * 9
        if ghost:
            for yy in range(722, 1210, 22):
                circle(im, x, yy, 2.5, EDGE)
        c = O if j < 4 else A
        if show_delta and abs(y - ref) > 2:
            line(im, (x, ref), (x, y), R, 6)
        circle(im, x, ref, 23, BG, c, 4)
        if highlight == j and v != d:
            c = R
        elif v != d:
            c = G
        circle(im, x, y, 15, c, BG, 3)
        if focus and j == 3:
            signal(im, x, y, t, c, 14)
        if show_delta and abs(y - ref) > 8:
            txt(im, x + 31, (ref + y) / 2, str(int(abs(v - d))), 32, R, "mb", "l")
    if highlight is not None and highlight != 3:
        j = highlight
        signal(im, 146 + 110 * j, 813 + (pred[j] - 40) * 9, t, R, 15)


def edge_scene(im, t, i):
    if i == 3:
        head(im, t, "거리는", "딱 두 가지")
        model(im, 1.15 - 0.14 * u(t, 9, 13.66), t, TRUE, False)
        txt(im, 247, 1405, "40 cm", 64, O, "mb", alpha=u(t, 9.34, 9.55))
        txt(im, 797, 1405, "80 cm", 64, A, "mb", alpha=u(t, 11.58, 11.82))
    elif i == 4:
        head(im, t, "경계를 가로질러", "여덟 칸만 보죠", 15.1)
        model(im, 1.01 * (1 - u(t, 13.96, 15.19)), t, TRUE, False, t > 15.03)
        if t > 15.21:
            rail(im, 1380)
            for x, x0 in [(91, 601), (971, 905)]:
                line(im, (x0, 947), (x, 1308), M, 2)
    elif i in (5, 6):
        head(
            im,
            t,
            "어느 쪽에" if i == 5 else "두 거리가",
            "붙어 있을까?" if i == 5 else "섞인다면?",
        )
        plot(im, t, TRUE, focus=i == 6, ghost=True)
        if i == 5:
            txt(
                im,
                540,
                1375,
                "왼쪽 네 칸은 앞쪽" if t < 18 else "오른쪽 네 칸은 뒤쪽",
                50,
                O if t < 18 else A,
            )
        else:
            k = u(t, 19.6, 21.8)
            roundbox(im, 206, 555, 540, 138, 19, None, G, 5)
            txt(im, 540, 1375, "4번 주변의 다섯 칸", 51, G, alpha=k)
    elif i == 7:
        head(im, t, "껍질 끝의", "거리 계산")
        rail(im, 624)
        for j, w in enumerate(DATA["weights"]):
            x = 204 + j * 165
            line(im, (256 + j * 110, 679), (x, 776), M, 2)
            c = O if j < 3 else A
            txt(im, x, 830, f"{j + 2}번", 38, M)
            txt(im, x, 925, f"{int(w * 100)}%", 58, c, "mb")
            box(im, x - 70, 998, 140, 8, c)
        p = u(t, 24.09, 24.5)
        q = u(t, 25.31, 25.7)
        txt(im, 345, 1124, f"오렌지  {D['nearWeight']}%", 54, O, alpha=p)
        txt(im, 770, 1124, f"벽  {100 - D['nearWeight']}%", 54, A, alpha=q)
        txt(im, 534, 1342, "40 × 0.7  +  80 × 0.3", 65, W, "mb", alpha=q)
    else:
        head(im, t, "껍질도 벽도", "없는 자리")
        k = u(t, 27.32, 28.12)
        plot(im, t, lerp(TRUE, BLUR, k), None, ghost=True)
        if t >= 28.13:
            words(im, 1373, [("4번", M), (f"{BLUR[3]:.0f} cm", G)], 72)


@lru_cache(3)
def layer(kind):
    img = Image.new("RGBA", (596, 520), "#0d314a")
    for j in range(31, 596, 41):
        line(img, (j, 0), (j, 520), "#17435f", 2)
    for j in range(21, 520, 41):
        line(img, (0, j), (596, j), "#17435f", 2)
    sect = Image.fromarray(fruit()).resize((428, 428), Image.Resampling.LANCZOS)
    if kind == 0:
        img.paste(sect, (48, 46), sect)
    else:
        mask = sect.getchannel("A")
        if kind == 1:
            mask = Image.fromarray(cv.GaussianBlur(np.array(mask), (81, 81), 17))
        img.paste("#6ce4ff", (48, 46, 476, 474), mask)
    return np.array(img)


def iso(im, kind, x, y, scale=0.91):
    pts = [
        (x + (a - b) * scale * 0.88, y + (a + b) * scale * 0.48)
        for a, b in [(-298, -260), (298, -260), (298, 260), (-298, 260)]
    ]
    for dy in (14, 9, 4):
        ImageDraw.Draw(im).polygon(
            [(u, v + dy) for u, v in pts], fill="#224765", outline=EDGE, width=3
        )
    warp(im, layer(kind), pts)
    ImageDraw.Draw(im).line(pts + [pts[0]], fill=M, width=2)
    return pts


def paper(im, t, i):
    if i in (10, 11):
        if i == 10:
            head(im, t, "허공에 뜬 점을", "어디로 보낼까?")
        else:
            head(im, t, "깊이 경계 보정", "SnapBack", 35.08)
        model(im, 1.1 - 0.8 * u(t, 33, 36.38), t)
        txt(im, 540, 1390, "오렌지  또는  벽", 51, M)
    elif i in (12, 13):
        if i == 12:
            head(im, t, "기존 모델은 고정", "보정망만 학습", 38.21)
        else:
            head(im, t, "사진을 단서로", "깊이 보정", 43.08)
        merge = u(t, 42.3, 44.01)
        scale = 0.72 + 0.22 * merge
        x = 531
        y = 1186 - 236 * merge
        iso(im, 1, x, y, scale)
        if merge < 0.95:
            for i0 in [-225, 0, 225]:
                for y0 in range(0, round(440 * (1 - merge)), 25):
                    circle(im, x + i0, y - y0, 2.6, A)
        iso(im, 0 if t < 43.94 else 2, x, y - 457 * (1 - merge), scale)
        if merge < 0.78:
            txt(im, 113, 545, "사진", 46, O, align="l")
            txt(im, 963, 1363, "깊이 지도", 45, A, align="r")
            if t > 38.2 and merge < 0.11:
                txt(im, 540, 959, "사진 특징 + 깊이", 38, W)
        else:
            txt(im, 536, 1358, "윤곽 주변의 거리 수정", 48, T)
            if t > 43.94:
                a = u(t, 43.94, 45.83) * 2 * pi
                x0 = -36 + 212 * cos(a)
                y0 = 212 * sin(a)
                signal(
                    im,
                    x + (x0 - y0) * scale * 0.88,
                    y + (x0 + y0) * scale * 0.48,
                    t,
                    G,
                    11,
                )
    elif i == 14:
        head(im, t, "확대할 때", "어디에서 가져올까?")
        for k in range(5):
            for j in range(5):
                x = 192 + j * 170
                y = 591 + 160 * k
                c = O if j < 2 + (k < 3) else A
                roundbox(
                    im, x - 72, y - 67, 144, 134, 13, "#633311" if c == O else "#134564"
                )
                circle(im, x, y, 12, c)
        px = 596
        py = 988
        a = u(t, 46.33, 48.18)
        signal(im, px, py, t, W, 11)
        for x, y in [(362, 910), (532, 910), (362, 1070)]:
            arrow(im, (x, y), (lerp(x, px, a), lerp(y, py, a)), G, 5, 17)
        txt(im, 540, 1393, "주변 값의 비중과 위치를 학습", 46, M)
    else:
        head(im, t, "경계에서 멀수록", "원래 깊이로", 50.49)
        model(im, 0.42 + 0.27 * u(t, 49.31, 51.79), t, MATCH, False)
        txt(im, 532, 1411, "경계 주변에 보정을 집중", 48, T)
        for j in range(52):
            theta = 2 * pi * j / 52
            a = 0.42 + 0.27 * u(t, 49.31, 51.79)
            circle(
                im,
                *point(
                    -80 + 310 * cos(theta), 310 * sin(theta), -290, a, 0.24 * sin(a)
                ),
                4,
                T,
            )


def comparison(im, t, i):
    before = CASES[0]
    right = CASES[4]
    if i in (16, 17):
        head(im, t, "여덟 칸으로", "직접 해 보면?" if i == 16 else "평균 오차 계산")
        plot(im, t, BLUR, focus=False, show_delta=True)
        if i == 16:
            txt(im, 540, 1379, "빈 원은 실제 위치", 45, M)
        else:
            txt(im, 540, 1317, "(4 + 12 + 12 + 4) ÷ 8", 51, W, "mb")
            txt(
                im,
                540,
                1420,
                f"평균 오차   {before['mae']:g} cm",
                52,
                G,
                alpha=u(t, 57.89, 58.1),
            )
    elif i in (18, 19):
        head(im, t, "색이 바뀌는 선에", "경계를 맞추면?")
        f = u(t, 61.62, 63.67)
        plot(im, t, lerp(BLUR, MATCH, f), focus=False)
        arrow(im, (531, 478), (531, 545), W, 5, 20)
        if t < 64.44:
            txt(im, 540, 1368, "앞쪽 4칸     뒤쪽 4칸", 49, M)
        else:
            txt(im, 540, 1368, f"평균 오차   {CASES[3]['mae']:g} cm", 65, T)
    elif i in (20, 21, 22):
        head(
            im,
            t,
            "벽에 주황색 띠가" if i == 20 else "주황색 띠 때문에",
            "한 칸 더 있다면?" if i == 20 else "벽이 앞으로 왔다",
        )
        k = u(t, 67.26, 68.56)
        j = u(t, 68.74, 69.9)
        plot(
            im,
            t,
            lerp(MATCH, SHIFT, j),
            4 if t > 70.21 else None,
            int(t >= 67.39),
            False,
            t > 70.21,
        )
        if t > 67.39:
            x = 641
            line(im, (531, 710), (531, 1209), M, 2)
            arrow(im, (531, 535), (x, 535), G, 5, 21)
        if i == 20:
            txt(im, 540, 1366, "벽의 색만 변경", 53, O, alpha=k)
        elif i == 21:
            txt(
                im, 540, 1366, "5번은 벽에 있어야 한다", 53, R, alpha=u(t, 70.27, 70.61)
            )
        else:
            txt(im, 540, 1316, f"{right['total']} cm ÷ 8", 51, W, "mb")
            txt(
                im,
                540,
                1420,
                f"평균 오차   {right['mae']:g} cm",
                55,
                R,
                alpha=u(t, 75.91, 76.15),
            )
    else:
        head(im, t, "선은 또렷한데", "오차는 더 크다", color=G)
        for j, (x, label, c, case) in enumerate(
            [(299, "흐린 깊이", A, before), (764, "한 칸 밀림", R, right)]
        ):
            y = 1163 - case["mae"] * 92
            roundbox(im, x - 100, y, 200, 1163 - y, 16, c)
            txt(im, x, y - 80, f"{case['mae']:g} cm", 70, c, "mb")
            txt(im, x, 1248, label, 50, W)
            txt(im, x, 1342, f"허공에 {case['floating']}개", 43, M)
        line(im, (82, 1163), (981, 1163), W, 4)


def result(im, t, i):
    head(im, t, "논문에서는", "경계를 더 잘 찾았나?" if i < 26 else "경계 F1 점수 상승")
    txt(im, 531, 568, "VGGT    /    360p", 53, W, "mb")
    if i == 24:
        im.paste(BASE.crop((0, 470, 1080, 650)), (0, 470))
        model(im, 0.6, t, BLUR, False)
        txt(im, 540, 1407, "연구진의 평가", 52, A)
        return
    for y in (769, 933, 1097, 1261):
        line(im, (180, y), (963, y), EDGE, 3)
        txt(
            im,
            122,
            y,
            str((1261 - y) // 16.4 if y == 1261 else round((1261 - y) / 16.4)).replace(
                ".0", ""
            ),
            32,
            M,
            "mb",
        )
    for x, lab, value, at, c in [
        (370, "보정 전", 6.5, 87.64, M),
        (772, "SnapBack", 21.9, 89.08, T),
    ]:
        txt(im, x, 1348, lab, 47, c)
        if t >= at:
            y = 1261 - 16.4 * value
            roundbox(im, x - 97, y, 194, 1261 - y, 12, c)
            txt(
                im,
                x,
                y - 69,
                str(value),
                79,
                c,
                "mb",
                alpha=0.68 + 0.32 * u(t, at, at + 0.35),
            )
    if i == 25:
        txt(im, 548, 989, "실제 윤곽과 얼마나 잘 맞을까?", 44, W)
    txt(im, 540, 1436, "높을수록 정확한 경계", 36, M)


def end_scene(im, t, i):
    f = u(t, 99.96, 101.15)
    a = 1.09 - 0.97 * u(t, 101.56, 105.27)
    pred = lerp(BLUR, MATCH, f)
    if i == 27:
        head(im, t, "처음에 본 점은", "두 거리가 섞인 값")
    elif i == 28:
        head(im, t, "어디에 붙여야", "맞을까?")
    elif i == 29:
        head(im, t, "껍질 끝이니까", "오렌지로", 99.97, T)
    else:
        head(im, t, "경계가 선명해도", "위치를 확인하자", 103.02, T)
    model(im, a, t, pred)
    if i == 28:
        words(im, 1404, [("오렌지?", O), ("벽?", A)], 55, 159)
    elif i == 27:
        txt(im, 540, 1404, "껍질 끝    /    52 cm", 56, G)
    elif t > 101.08:
        txt(im, 540, 1404, "껍질 끝    /    40 cm", 56, T)


def frame(t):
    i = next((j for j, q in enumerate(C) if t < q["until"]), len(C) - 1)
    im = BASE.copy()
    [open_scene, edge_scene, paper, comparison, result, end_scene][C[i]["scene"]](
        im, t, i
    )
    footer(im, t, i)
    return im


def proof():
    times = [
        0.61,
        3.19,
        5.8,
        12.2,
        15.92,
        18.48,
        21.5,
        26.3,
        29.55,
        31,
        35.93,
        39.05,
        41.2,
        43.24,
        44.71,
        48.13,
        51.38,
        54.2,
        58.85,
        62.32,
        65.02,
        68.11,
        69.56,
        71.44,
        76.61,
        78.74,
        84.18,
        90.09,
        94.2,
        97.71,
        101.2,
        104.94,
    ]
    board = Image.new("RGB", (8 * 197, 4 * 350))
    for j, t in enumerate(times):
        board.paste(
            frame(t).resize((197, 350), Image.Resampling.LANCZOS),
            (j % 8 * 197, j // 8 * 350),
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
            if n == 14:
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
