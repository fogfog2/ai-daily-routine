"""Episode 80. One parcel, two memory layouts and a controlled location test."""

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
MEAN = DATA["pixelsums"].astype(float) / 96**2
O = "#b0ff66"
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
    txt(im, 969, 108, "29 DEC 2026     /     80", 30, M, "mb", "r")
    line(im, (82, 155), (970, 155), EDGE, 4)
    return im


BASE = scene()
# Reveal values in both the graphic and the subtitle at the spoken beat.
splits = {
    0: ("초록", 1.56),
    2: ("스티커는", 6.65),
    3: ("나중에", 10.93),
    4: ("다시", 14.25),
    6: ("오래된", 20.34),
    7: ("각", 24.87),
    9: ("448개만", 32.65),
    10: ("일곱", 37.46),
    11: ("나머지", 40.94),
    12: ("16개로", 44.59),
    13: ("모두", 50.08),
    16: ("특징으로", 58.49),
    17: ("차이가", 61.65),
    18: ("지금", 65.78),
    19: ("첫", 69.66),
    20: ("왼쪽이란", 73.24),
    22: ("17위로", 79.51),
    25: ("초록색의", 87.92),
    26: ("어느", 91.91),
    27: ("스물두", 96.64),
    28: ("일곱", 101.18),
    30: ("두", 107.64),
    31: ("관한", 112.22),
    32: ("한", 116.64),
    33: ("정답은", 122.5),
    34: ("어떤", 125.85),
}
extra = {
    12: ("그", 46.00),
    17: ("열다섯", 62.93),
    28: ("스물두", 102.10),
    32: ("3퍼센트포인트", 117.86),
}


def caption(i, t):
    s = C[i]["text"]
    if i in splits:
        word, at = splits[i]
        split = s.index(" " + word)
        if i in extra and t >= at:
            cut, instant = extra[i]
            return (
                s[split + 1 : s.index(" " + cut)] if t < instant else s[s.index(cut) :]
            )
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
        "Luo & Li   /   arXiv  2612.47016"
        if 5 <= i <= 13 or 31 <= i <= 32
        else "AI Daily   /   딸기 선별대"
    )
    badge = (
        "논문 보고값"
        if i in (31, 32)
        else "논문 원리 도식"
        if 5 <= i <= 13
        else "합성 장면"
        if i < 5 or i >= 33
        else "RGB 축소 실험"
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
            if i in extra:
                times.insert(2, extra[i][1])
        for a, b in itertools.pairwise(times):
            assert a < b
            rows.extend([seconds(a) + " --> " + seconds(b), caption(i, a), ""])
    (OUT / "ko.vtt").write_text("\n".join(rows), encoding="utf8")
    shutil.copyfile(WORK / "script.txt", OUT / "script.txt")


IMGS = [
    Image.open(WORK / (name + ".png")).convert("RGB")
    for name in ("blank", "large-L", "large-R", "small-L", "small-R")
]
ARR = [np.asarray(im) for im in IMGS]
LARGE = CASES[7]
TINY = CASES[29]
COUNT = [
    [sum(c[key] for c in CASES[22 * i : 22 * (i + 1)]) for key in ("full", "pooled")]
    for i in (0, 1)
]
assert (LARGE["ranks"], TINY["ranks"], COUNT) == ([1, 1], [17, 17], [[7, 22], [7, 2]])
assert all(q["pooled_color_only"] == False for q in CASES[:20])


def label(im, y, s, col=M, size=44, alpha=1):
    txt(im, 533, y, s, size, col, width=910, alpha=alpha)


def mark(im, x, y, t, r=48, c=O):
    circle(im, x, y, r + 7 + 3 * sin(t * 5), None, c, 5)
    circle(im, x, y, r + 17 + 4 * sin(t * 5), None, W, 2)


def bead(im, x, y, r, c):
    circle(im, x, y, r, c)


@lru_cache(48)
def thumb(j, w):
    return IMGS[j].resize((w, w), Image.Resampling.LANCZOS)


def front(im, j, x, y, w):
    w = round(w)
    im.paste(thumb(j, w), (round(x - w / 2), round(y - w / 2)))


def floating(im, j, x, y, w, theta=0, pitch=-0.2, roll=0, focus=False, t=0):
    # A rigid shallow crate, all coordinates including the tag share one projection.
    def point(a, b, h=0):
        a, b = a * w, b * w
        a, z = a * cos(theta) + h * sin(theta), h * cos(theta) - a * sin(theta)
        b, z = b * cos(pitch) - z * sin(pitch), b * sin(pitch) + z * cos(pitch)
        a, b = a * cos(roll) - b * sin(roll), b * cos(roll) + a * sin(roll)
        f = 2300 / (2300 + z)
        return x + a * f, y + b * f

    def ring(h):
        return [
            point(a, b, h)
            for a, b in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
        ]

    pts = np.float32(ring(0))
    back = ring(0.068 * w)
    dr = ImageDraw.Draw(im)
    for k in range(4):
        dr.polygon(
            [tuple(pts[k - 1]), tuple(pts[k]), back[k], back[k - 1]],
            fill="#1e3a49",
            outline="#587687",
            width=2,
        )
    origin = np.floor(pts.min(0)).astype(int) - 1
    size = np.ceil(pts.max(0) - origin).astype(int) + 2
    mat = cv.getPerspectiveTransform(
        np.float32([[0, 0], [767, 0], [767, 767], [0, 767]]), np.float32(pts - origin)
    )
    alpha = np.zeros((size[1], size[0]), np.uint8)
    cv.fillConvexPoly(alpha, np.int32(np.rint(pts - origin)), 255, lineType=cv.LINE_AA)
    part = cv.warpPerspective(
        ARR[j], mat, tuple(size), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
    )
    im.paste(Image.fromarray(part), tuple(origin), Image.fromarray(alpha))
    px, py = point((1.5 if j in (1, 3) else 6.5) / 8 - 0.5, -0.4375)
    if focus:
        mark(im, px, py, t, w * (0.071 if j < 3 else 0.032))
    return px, py


def entry(n):
    return C[n]["start"]


def phase(t, i):
    return u(t, entry(i), C[i]["end"])


def current(t):
    return next((k for k, v in enumerate(C) if t < v["until"]), len(C) - 1)


def sequence(im, center, y, unit=525, angle=0.27):
    for i in range(1, 23):
        x = 531 + (i - center) * unit
        if -unit * 0.52 < x < 1080 + unit * 0.52:
            w = unit * 0.86
            floating(im, int(i == 8), x, y, w, angle, -0.17)
            col = O if i == 8 else M
            txt(
                im,
                max(65, min(1004, x)),
                y + w * 0.59 + 37,
                str(i).rjust(2, "0"),
                49,
                col,
                "mb",
            )


def dots(im, x, y, w, c, n=8):
    step = w / n
    for j in range(n):
        for k in range(n):
            bead(im, x + (k + 0.5) * step, y + (j + 0.5) * step, max(2, step * 0.34), c)


def slot(im, x, y, w, h, col="#142d41", edge="#35617d", n=8):
    roundbox(im, x, y, w, h, 11, col, edge, 2)
    s = min(w, h) * 0.84
    dots(im, x + (w - s) / 2, y + (h - s) / 2, s, A if n == 8 else T, n)


def rail(im, y, idx=0, marker=8, time=23, number=True):
    # Two rows of eleven on a single time axis.
    for i in range(22):
        n = i + 1
        x = 119 + i % 11 * 83
        yy = y + i // 11 * 104
        active = (idx == 2 or n in D["keep"][idx]) and n <= time
        if idx == 2:
            active = n <= time
        color = ("#174354" if n <= 20 else "#214886") if active else "#101f2c"
        edge = (T if n <= 20 else A) if active else EDGE
        if n == marker:
            edge = O if active else R
        roundbox(im, x - 35, yy - 38, 70, 77, 12, color, edge, 4 if n == marker else 2)
        txt(
            im,
            x,
            yy,
            str(n),
            37,
            O if n == marker else W if active else "#6d7a8a",
            "mb",
        )
        if not active and n == marker:
            line(im, (x - 28, yy + 27), (x + 28, yy - 27), R, 5)


def rgb(v):
    return tuple(np.clip(np.rint(v), 0, 255).astype(int))


def tile_pos(j, w=704, y=880):
    k = w / 8
    return 532 - w / 2 + (j % 8 + 0.5) * k, y - w / 2 + (j // 8 + 0.5) * k


def pixel_tile(im, j, k, x, y, s, f=0, edge=None):
    s = int(round(s))
    if f < 1:
        tile = patch(j, k, s)
        if f > 0:
            tile = Image.blend(tile, Image.new("RGB", (s, s), rgb(MEAN[j, k])), f)
        im.paste(tile, (round(x - s / 2), round(y - s / 2)))
    else:
        box(im, x - s / 2, y - s / 2, s, s, rgb(MEAN[j, k]))
    if edge:
        box(im, x - s / 2, y - s / 2, s, s, None, edge, 3)


@lru_cache(1152)
def patch(j, k, s):
    l = k % 8 * 96
    top = k // 8 * 96
    return (
        IMGS[j]
        .crop((l, top, l + 96, top + 96))
        .resize((s, s), Image.Resampling.BILINEAR)
    )


def matrix(im, j, t, f=0, spread=0, highlight=None, dim=False):
    for k in range(64):
        x, y = tile_pos(k, 688 + 92 * spread, 903)
        edge = None
        if highlight is not None and k in highlight:
            edge = O if k == 1 else A
        pixel_tile(im, j, k, x, y, 83, f, edge)
        if dim and not edge:
            box(im, x - 41, y - 41, 82, 82, "#132435")


def start_scene(im, t, i):
    if i < 2:
        head(im, t, "여덟 번째 상자를", "기억해 보세요", color=O)
        for y in [520, 1321]:
            line(im, (0, y), (1080, y), EDGE, 5)
            line(im, (0, y + 14), (1080, y + 14), "#354959", 2)
        v = u(t, 2.91, 5.26)
        dx = 532 - 784 * (14 * v)
        for j in range(7, 23):
            x = dx + 784 * (j - 8)
            if -420 < x < 1500:
                floating(
                    im,
                    int(j == 8),
                    x,
                    918,
                    680,
                    0.14 - 0.1 * sin(t * 1.2),
                    -0.21,
                    0.014,
                    j == 8 and 1.22 < t < 2.91,
                    t,
                )
        label(im, 1416, f"{round(8 + 14 * v):02d}    /    22", A, 53)
    elif i == 2:
        head(im, t, "초록 스티커는", "어느 쪽이었을까?", color=O)
        floating(im, 0, 532, 931, 671, 0.04 * sin(t * 2), -0.14)
        for j, x in enumerate([322, 742]):
            k = 0.55 + 0.45 * sin(4 * t + j * pi)
            roundbox(im, x - 64, 567, 128, 116, 15, DARK, O, 3)
            txt(im, x, 622, "?", 73, O, "mb", alpha=k)
            txt(im, x, 1380, ["왼쪽", "오른쪽"][j], 50, W)
    elif i == 3 or i == 4:
        head(im, t, "질문이 올 때는", "이미 지나간 장면", 11.05)
        q = u(t, 9.06, 14.82)
        sequence(im, 7.02 + 14.98 * q, 823, 496)
        rail(im, 1214, 2, 8, round(7 + 15 * q))
        label(im, 1430, "실시간 영상  ·  다시 보기 없음", M, 39)
    elif i < 7:
        head(im, t, "영상 기억 장치", "SEU-Mem", 16.82)
        y = 760
        for k in [0, 1]:
            x = 326 + k * 420
            floating(im, 0, x, y, 332, 0.08, -0.18)
            txt(im, x, 991, str(21 + k) + "번째", 36, M)
        label(im, 490, "최근 두 장", A, 44, alpha=u(t, 18.3, 18.57))
        for k in range(5):
            x = 190 + 171 * k
            if t < 20.34:
                front(im, int(k == 1), x, 1241, 142)
            else:
                scale = u(t, 20.36 + k * 0.17, 21.44 + k * 0.17)
                if scale < 0.5:
                    front(im, int(k == 1), x, 1241, 142)
                else:
                    slot(im, x - 68, 1173, 136, 136, n=4)
        label(im, 1418, "이전 장면 중 일부를 보관", T, 43, alpha=u(t, 20.32, 20.71))
    else:
        head(
            im,
            t,
            "사진을 나눠서",
            "특징을 숫자로" if i == 7 else "한 칸을 한 토큰으로",
            24.88 if i == 7 else 27.46,
        )
        f = u(t, 24.74, 26.74)
        matrix(im, 1, t, f, u(t, 23.12, 24.64))
        if i == 7:
            label(im, 1401, "가로 8칸   ×   세로 8칸", M, 47)
        else:
            x, y = tile_pos(1, 780, 903)
            mark(im, x, y, t, 55)
            label(im, 1401, "한 장에 64토큰", A, 60)


def budget(im, t, i):
    if i == 9:
        head(im, t, "읽어 들이는 양을", "같게 맞추면?")
        for j in range(7):
            for k in range(64):
                x = 119 + k % 8 * 109
                y = 517 + (j * 8 + k // 8) * 15
                col = A if j < 2 else T
                if t > 30.05 + (j * 64 + k) * 0.0047:
                    roundbox(im, x, y, 85, 9, 4, col)
        # 56 rows, eight units per row.
        label(im, 1438, str(D["tokens"]) + " 토큰", W, 66, u(t, 32.65, 32.87))
        return
    if i == 10:
        head(im, t, "한 장에 64개씩", "몇 장이 남을까?")
    elif i == 11:
        head(im, t, "최근 두 장은", "그대로 보관")
    elif i == 12:
        head(im, t, "지난 장면은", "16개로 요약", 44.59)
    else:
        head(im, t, "같은 448토큰", "더 많은 순간")
    for k in range(2):
        x = 379 + 304 * k
        slot(im, x - 110, 523, 220, 220)
    label(im, 823, "최근    2 × 64  =  128", A, 50, alpha=u(t, 39.17, 39.48))
    line(im, (94, 896), (972, 896), EDGE, 3)
    old = u(t, 44.65, 47.37)
    for j in range(5):
        x0 = 183 + 174 * j
        for a in range(4):
            x = x0 + (-40 if a % 2 == 0 else 40) * (1 + old * 0.025)
            y = 1092 + (-40 if a < 2 else 40) * (1 + old * 1.17)
            step = 18 - 1.5 * old
            if old > 0.12:
                roundbox(im, x - 38, y - 37, 76, 74, 9, "#0d353d", "#26786e", 2)
            for y0 in range(4):
                for x1 in range(4):
                    bead(
                        im,
                        x + (x1 - 1.5) * step,
                        y + (y0 - 1.5) * step,
                        6,
                        T if i > 10 else A,
                    )
        if old < 0.12:
            roundbox(im, x0 - 82, 1010, 164, 164, 9, None, "#35617d", 3)
    if i == 10:
        label(im, 1378, "448 ÷ 64   =   7장", W, 65, alpha=u(t, 37.47, 37.68))
    if i == 11:
        label(im, 1350, "이전    5 × 64  =  320", T, 52, alpha=u(t, 40.9, 41.20))
    if i >= 12:
        label(im, 1312, "이전   20 × 16  =  320", T, 49, alpha=u(t, 46.93, 47.16))
        label(im, 1420, "2장 + 20장   =   22장", O, 61, alpha=u(t, 50.05, 50.27))


def features(im, t, i):
    if i == 14 or i == 15:
        head(im, t, "어떤 칸을 남겨야", "기억할 수 있을까?")
        floating(
            im,
            1,
            535,
            915,
            743,
            0.3 - 0.32 * u(t, 52.12, 56.5),
            -0.24 + 0.24 * u(t, 52.12, 56.5),
            0,
            True,
            t,
        )
        label(im, 1407, "여덟 번째 상자", O, 48)
    elif i == 16:
        head(im, t, "이 실험에서는", "평균 색을 저장")
        matrix(im, 1, t, u(t, 57.33, 59), u(t, 56.82, 57.9))
        label(im, 1411, "칸마다 빨강 · 초록 · 파랑의 평균", M, 41)
    elif i == 17:
        head(im, t, "이전 상자와", "색 차이가 큰 칸", 61.62)
        if t < 62.9:
            matrix(im, 1, t, 1, 0)
            x = tile_pos(1, 688, 903)[0]
            roundbox(im, 159, 1332, 91, 91, 8, rgb(MEAN[0].mean(0)), W, 2)
            txt(im, 278, 1379, "이전 상자의 전체 평균 색", 43, M, "b", "l", 691)
            k = min(63, int(u(t, 59.84, 62.8) * 63))
            x0, y0 = tile_pos(k, 688, 903)
            box(im, x0 - 42, y0 - 42, 84, 84, None, W, 4)
        else:
            matrix(im, 1, t, 1, 0, D["top"][0], True)
            label(im, 1378, "차이가 큰 15칸", A, 57)
    elif i in (18, 19, 20):
        head(
            im,
            t,
            *[
                ("한 장을 요약한", "15칸과 평균 한 칸"),
                ("큰 스티커의", "선택 순위"),
                ("색을 저장할 때", "칸 번호도 함께"),
            ][i - 18],
        )
        f = u(t, 64.65, 65.86)
        for rank, k in reversed(list(enumerate(D["top"][0]))):
            x0, y0 = tile_pos(k, 688, 903)
            x1, y1 = 532 + (rank % 4 - 1.5) * 176, 907 + (rank // 4 - 1.5) * 176
            x, y = lerp(x0, x1, f), lerp(y0, y1, f)
            pixel_tile(im, 1, k, x, y, round(83 + 65 * f), 1, O if k == 1 else A)
            if f == 1 and i == 20:
                txt(im, x, y, str(k + 1), 54, W, "mb")
        if t >= 65.90:
            box(im, 722, 1097, 148, 148, rgb(MEAN[1].mean(0)), G, 4)
            txt(im, 796, 1171, "평균", 42, G)
        if i == 18:
            label(im, 1395, "총 16토큰", T, 55, alpha=u(t, 66.1, 66.36))
        if i == 19:
            mark(im, 268, 643, t, 94)
            label(im, 1397, "64칸 중 1위", O, 61, alpha=u(t, 69.64, 69.94))
        if i == 20:
            label(im, 1397, "2번 칸    ·    왼쪽", O, 59, alpha=u(t, 73.21, 73.5))


def small_scene(im, t, i):
    if i == 21:
        head(im, t, "이번엔 스티커를", "작게 줄이면?")
        front(im, 0, 532, 915, 768)
        width = 80 - 56 * u(t, 75.63, 77.24)
        x, y = tile_pos(1, 768, 915)
        box(im, x - width / 2, y - width / 2, width, width, O)
        mark(im, x, y, t, width * 0.76)
        label(im, 1418, "한 변 80 px   →   24 px", M, 51)
    elif i in (22, 23):
        head(im, t, "작은 스티커는", "몇 위일까?" if i == 22 else "15칸 밖으로")
        f = u(t, 77.67, 79.36)
        x = 532
        pixel_tile(im, 3, 1, x, 688, 297, f, O)
        label(im, 907, "2번 칸의 평균 색", M, 40)
        for j, k in enumerate(DATA["order"][29, 0, :18]):
            x0 = 125 + (j % 9) * 102
            y0 = 1032 + (j // 9) * 135
            if k == 1 and t < 79.5:
                continue
            pixel_tile(im, 3, int(k), x0, y0, 81, 1, (A if j < 15 else R))
            txt(im, x0, y0 + 64, str(j + 1), 31, (A if j < 15 else R), "mb")
        if t >= 79.5:
            mark(im, 839, 1167, t, 49, R)
            label(im, 1399, "17위    ·    선택에서 제외", R, 56)
    elif i >= 24:
        if i == 24:
            head(im, t, "전체 평균에", "단서가 남을까?")
        elif i == 25:
            head(im, t, "위치를 옮겨도", "초록색의 양은 같다", 87.92)
        else:
            head(im, t, "저장한 값이 같아", "좌우 구별 불가", 91.91, color=R)
        for j, x in enumerate([298, 767]):
            front(im, 3 + j, x, 753, 408)
            if i != 24:
                mark(im, x + (-127.5 if j == 0 else 127.5), 574.5, t, 18)
            if i == 26:
                for r, k in enumerate(D["top"][1]):
                    pixel_tile(
                        im, 3 + j, k, x + (r % 5 - 2) * 60, 1055 + r // 5 * 58, 49, 1
                    )
            roundbox(im, x - 146, 1226, 292, 94, 12, rgb(MEAN[3 + j].mean(0)), M, 2)
            txt(im, x, 1271, "전체 평균", 39, W)
        if i >= 25:
            txt(im, 532, 1274, "=", 63, G, "mb")
        label(
            im,
            1412,
            (
                "왼쪽 입력        오른쪽 입력"
                if i < 26
                else "15칸도 일치    ·    평균도 일치"
            ),
            T if i < 26 else R,
            43,
        )


def report(im, t, i):
    if i == 27:
        head(im, t, "스티커가 나타날", "순서를 바꾸면?")
        k = 1 + round(21 * u(t, 94.22, 98.36))
        front(im, 1, 532, 780, 489)
        rail(im, 1156, 2, k)
        label(im, 1422, f"{k}번째 상자에 표시", O, 46)
    elif 28 <= i <= 30:
        small = i > 28
        if small:
            head(im, t, "작은 스티커", "좌우를 구별한 횟수")
        else:
            head(im, t, "큰 스티커", "좌우를 구별한 횟수")
        for j, (which, name, y, at) in enumerate(
            [
                ("full", "원래 64칸", 570, 101.16),
                ("pooled", "요약 16칸", 1036, 107.66 if small else 102.12),
            ]
        ):
            txt(im, 85, y, name, 46, M, align="l")
            if t >= at:
                c = O if not small or not j else R
                txt(im, 980, y, f"{COUNT[int(small)][j]} / 22", 65, c, "mb", "r")
                for n, rec in enumerate(CASES[int(small) * 22 : (int(small) + 1) * 22]):
                    x = 119 + (n % 11) * 83
                    cy = y + 116 + n // 11 * 98
                    ok = rec[which]
                    roundbox(
                        im,
                        x - 35,
                        cy - 39,
                        70,
                        78,
                        10,
                        ("#15543e" if ok else "#122438"),
                        T if ok else EDGE,
                    )
                    txt(im, x, cy, rec["frame"], 37, T if ok else "#738399", "mb")
            else:
                for n in range(22):
                    roundbox(
                        im,
                        84 + n % 11 * 83,
                        y + 77 + n // 11 * 98,
                        70,
                        78,
                        10,
                        "#132437",
                        EDGE,
                    )
        label(im, 1427, "초록색은 좌우를 구별한 경우", M, 40)
    elif i in (31, 32):
        head(im, t, "논문 속 영상 퀴즈", "같은 448토큰으로")
        label(im, 569, "EgoSchema-500", A, 56)
        label(im, 649, "SEU-Unnorm Prior    /    정답률", M, 37)
        for j, (lab, val) in enumerate([("7장", 43.8), ("22장", 46.8)]):
            y = 818 + 223 * j
            txt(im, 99, y, lab, 48, W, align="l")
            roundbox(im, 254, y - 40, 712, 80, 9, "#172b40")
            c = A if j == 0 else T
            if t > 113.85 + j * 1.11:
                roundbox(im, 254, y - 40, 712 * val / 100, 80, 9, c)
                txt(im, 936, y, f"{val:.1f}%", 55, c, "mb", "r")
        label(im, 1241, "+3.0%p", O, 95, alpha=u(t, 117.86, 118.12))
        label(im, 1415, "영상 500편  ·  5개 보기 중 선택", M, 40)
    else:
        head(
            im,
            t,
            "여덟 번째 상자는",
            "왼쪽이었습니다" if i == 33 else "무엇을 남겨야 할까?",
            122.5 if i == 33 else 125.79,
            color=O,
        )
        a = u(t, 121.94, 122.55)
        b = u(t, 124.3, 128.8)
        floating(
            im,
            int(t >= 122.5),
            532,
            900,
            704,
            0.15 - 0.13 * a + 0.18 * b,
            -0.16,
            -0.013,
            t >= 122.5,
            t,
        )
        if i == 33:
            label(im, 1385, "08     /     22", A, 52)
        else:
            label(im, 1385, "오래 기억하기   ·   세부 정보 남기기", T, 43)


def frame(t):
    i = current(t)
    im = BASE.copy()
    if i < 9:
        start_scene(im, t, i)
    elif i < 14:
        budget(im, t, i)
    elif i < 21:
        features(im, t, i)
    elif i < 27:
        small_scene(im, t, i)
    else:
        report(im, t, i)
    footer(im, t, i)
    return im


def proof():
    times = [
        1.71,
        3.91,
        6.63,
        12.18,
        14.56,
        17.4,
        21.23,
        25.78,
        28.96,
        34.27,
        38.34,
        42.31,
        45.58,
        47.95,
        51.11,
        54.15,
        58.77,
        60.54,
        63.4,
        65.11,
        66.41,
        70.35,
        74.36,
        76.22,
        79.14,
        81.15,
        85.04,
        88.96,
        93.4,
        96.45,
        103.32,
        106.12,
        108.91,
        119.6,
        123.55,
        128.41,
    ]
    board = Image.new("RGB", (6 * 194, 6 * 345))
    for j, t in enumerate(times):
        board.paste(
            frame(t).resize((194, 345), Image.Resampling.LANCZOS),
            (j % 6 * 194, j // 6 * 345),
        )
    board.save(WORK / "proof.jpg", quality=94, subsampling=0)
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
            if n == 42:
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
