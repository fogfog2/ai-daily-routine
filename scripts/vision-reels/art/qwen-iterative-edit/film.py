"""AI Daily 78. Project real RGB samples on registered planes and inspect the residual."""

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
from experiment import BOX, POINT, inputs, outside
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "video-runtime" / HERE.name
OUT = ROOT / "ai-concepts/media/vision" / HERE.name
OUT.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(HERE.parent / "sensor-lab"))
import itertools

from ink import box, circle, glyph, lerp, line

cv.setNumThreads(1)
C = json.loads((WORK / "timeline.json").read_text("utf8"))
D = json.loads((WORK / "results.json").read_text("utf8"))
DATA = np.load(WORK / "measures.npz")
DIFF = DATA["maxRGB"]
DAY, BEFORE, AFTER = inputs(WORK)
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
COLORS = [R, T, A]


def count(pad, d):
    return next(
        r["changed"] for r in D["conditions"] if r["pad"] == pad and r["threshold"] == d
    )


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
    txt(im, 969, 108, "31 DEC 2026     /     78", 30, M, "mb", "r")
    line(im, (82, 155), (970, 155), EDGE, 4)
    return im


BASE = scene()
# Reveal values in both the graphic and the subtitle at the spoken beat.
splits = {
    3: ("연속", 10.15),
    4: ("최대", 13.23),
    6: ("달이", 19.13),
    8: ("야간", 25.72),
    9: ("나머지", 29.38),
    11: ("같은", 36.10),
    13: ("16으로", 41.14),
    14: ("세", 44.32),
    15: ("148입니다.", 47.52),
    17: ("달라진", 53.69),
    18: ("1,581픽셀입니다.", 55.76),
    19: ("단", 60.07),
    21: ("사각형을", 66.41),
    22: ("한", 70.74),
    23: ("도장", 74.3),
    25: ("꼭", 81.70),
    26: ("원본과", 85.55),
}


def caption(i, t):
    s = C[i]["text"]
    if i in splits:
        word, at = splits[i]
        split = s.index(" " + word)
        if i in (15, 18):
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
        "Alibaba Cloud   /   Qwen-Image-3.5"
        if i < 25
        else "Scott Bauer   /   USDA ARS   K9188-1"
    )
    txt(im, 82, 1739, src, 27, M, "r", "l", 550)
    txt(
        im, 967, 1739, "공개 예시 분석" if i < 25 else "상품 적용 예시", 28, M, "r", "r"
    )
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


def corners(im, x, y, w, h, c=G, k=30, lw=6):
    for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        a, b = x + w * i, y + h * j
        line(im, (a, b), (a + (1 - 2 * i) * k, b), c, lw)
        line(im, (a, b), (a, b + (1 - 2 * j) * k), c, lw)


def paste(im, a, x, y):
    im.paste(Image.fromarray(a), (round(x), round(y)))


def project(im, src, cx, cy, w, yaw=0, pitch=0, roll=0, depth=0, outline=EDGE):
    # Perspective projection of a rigid rectangular plane. Pixels remain in source coordinates.
    h = w * src.shape[0] / src.shape[1]
    pts = []
    for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        x, z = x * cos(yaw), -x * sin(yaw)
        y, z = y * cos(pitch) - z * sin(pitch), y * sin(pitch) + z * cos(pitch)
        x, y = x * cos(roll) - y * sin(roll), x * sin(roll) + y * cos(roll)
        f = 1850 / (1850 + z + depth)
        pts.append((cx + x * f, cy + y * f))
    p = np.float32(pts)
    x0, y0 = np.floor(p.min(0)).astype(int) - 1
    w1, h1 = np.ceil(p.max(0) - [x0, y0]).astype(int) + 2
    q = np.float32(p - [x0, y0])
    mat = cv.getPerspectiveTransform(
        np.float32(
            [
                [0, 0],
                [src.shape[1] - 1, 0],
                [src.shape[1] - 1, src.shape[0] - 1],
                [0, src.shape[0] - 1],
            ]
        ),
        q,
    )
    tile = cv.warpPerspective(
        src, mat, (w1, h1), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
    )
    mask = np.zeros((h1, w1), np.uint8)
    cv.fillConvexPoly(mask, np.int32(np.rint(q)), 255, lineType=cv.LINE_AA)
    im.paste(Image.fromarray(tile), (int(x0), int(y0)), Image.fromarray(mask))
    if outline:
        ImageDraw.Draw(im).line([tuple(v) for v in pts + [pts[0]]], outline, width=2)
    return p


@lru_cache(10)
def sample(idx):
    return cv.resize(
        [DAY, BEFORE, AFTER][idx], (800, 1000), interpolation=cv.INTER_AREA
    )


def full(im, idx, w=670, y=902):
    h = round(w * 1.25)
    paste(
        im,
        cv.resize(sample(idx), (w, h), interpolation=cv.INTER_AREA),
        532 - w / 2,
        y - h / 2,
    )


def focus(im, z=1, reveal=0, mark=False, src=BEFORE):
    # Track the stamp while travelling between full poster and a 288 x 208 crop.
    w, h = round(lerp(672, 900, z)), round(lerp(840, 650, z))
    x, y = 532 - w // 2, 889 - h // 2
    span = 1536 * (288 / 1536) ** z
    sc = w / span
    left = 1536 - span
    matrix = np.float32([[sc, 0, -left * sc], [0, sc, 0]])
    view = cv.warpAffine(src, matrix, (w, h))
    cut = round(w * reveal)
    if cut > 0:
        new = cv.warpAffine(AFTER, matrix, (w, h))
        view[:, :cut] = new[:, :cut]
    paste(im, view, x, y)
    if 0 < cut < w:
        line(im, (x + cut, y - 4), (x + cut, y + h + 4), T, 5)
        circle(im, x + cut, y + h, 10, T)
    if mark:
        corners(
            im,
            x + (BOX[0] - left) * sc,
            y + 32 * sc,
            224 * sc,
            144 * sc,
            G,
            19 + z * 14,
            5,
        )
    return lambda px, py: (x + (px - left) * sc, y + py * sc)


def opener(im, t, i):
    head(im, t, "도장 색만", "바뀌었을까?", None, A)
    z = u(t, 0.55, 2.4)
    v = u(t, 2.48, 3.87)
    focus(im, z, v, t < 2.48 or t > 4.93)
    if t < 4.95:
        txt(
            im,
            530,
            1409,
            "빨강    →    청록" if t > 2.3 else "오른쪽 위의 작은 도장",
            53,
            T if t > 2.3 else M,
        )
    else:
        txt(im, 530, 1385, "경계 밖의 픽셀은?", 59, G, alpha=u(t, 4.95, 5.47))


def input_scene(im, t, i):
    if i == 3:
        head(im, t, "Qwen-Image-3.5", "연속 편집", 9.72)
        a = u(t, 7.8, 10.15)
        for k in [2, 1, 0]:
            project(
                im,
                sample(k),
                532 + (k - 1) * 246 * a,
                898 + abs(k - 1) * 35,
                505 - 143 * a,
                (k - 1) * -0.48 * a,
                0.05,
                (k - 1) * 0.075 * a,
                90 * abs(k - 1),
            )
        txt(
            im,
            532,
            1366,
            "낮    →    밤    →    도장 색 변경",
            48,
            M,
            alpha=u(t, 9.63, 10.2),
        )
    elif i == 4:
        head(im, t, "참조 이미지", "한 번에 최대 10장", 13.35)
        for k in range(10):
            v = u(t, 11.59 + 0.132 * k, 11.99 + 0.132 * k)
            if v == 0:
                continue
            a, b = divmod(k, 5)
            x = 103 + 173 * b
            y = 620 + 282 * a + (1 - v) * 45
            roundbox(im, x, y, 157, 217, 18, DARK, A if k == 0 else "#3b526f", 3)
            if k == 0:
                paste(
                    im,
                    cv.resize(sample(0), (145, 181), interpolation=cv.INTER_AREA),
                    x + 6,
                    y + 18,
                )
            else:
                txt(im, x + 78, y + 107, f"{k + 1:02}", 56, A, "mb", alpha=v)
        txt(im, 531, 1327, "여러 장을 함께 참고할 때", 45, M, "r")
    elif i == 5:
        head(im, t, "이번에는", "한 장에서 시작", 15.62)
        v = u(t, 15.27, 16.36)
        project(
            im,
            sample(0),
            lerp(182, 532, v),
            lerp(728, 888, v),
            lerp(145, 654, v),
            0.45 * sin(v * pi),
        )
        txt(im, 532, 1390, "첫 입력    /    낮 포스터", 43, M)
    elif i == 6:
        head(im, t, "첫 번째 편집", "야간 행사로 변경", 17.85)
        v = u(t, 17.97, 19.28)
        a = sample(0).copy()
        pos = round(v * 1000)
        a[:pos] = sample(1)[:pos]
        w = 656
        paste(im, cv.resize(a, (w, 820), interpolation=cv.INTER_AREA), 204, 475)
        if 0 < pos < 1000:
            line(im, (197, 475 + 0.82 * pos), (867, 475 + 0.82 * pos), A, 5)
        if 19.22 < t < 20.3:
            circle(im, 652, 773, 62, None, G, 6)
        if t >= 20.3:
            corners(im, 251, 1162, 552, 115, G, 26, 5)
        txt(im, 532, 1375, "달빛과 저녁 시간표", 46, G, alpha=u(t, 19.03, 19.44))


def second(im, t, i):
    if i == 7:
        head(im, t, "두 번째 편집", "도장만 청록색으로", 22.22, T)
        focus(im, u(t, 21.94, 23.20), 0, True)
        txt(im, 532, 1396, "NIGHT 글자는 유지", 47, G)
    elif i == 8:
        head(im, t, "다시 보낼 것은", "직전 결과와 새 지시", 24.8)
        v = u(t, 24.11, 25.35)
        project(im, sample(1), lerp(532, 321, v), 893, lerp(643, 403, v), -0.22 * v)
        if t >= 25.29:
            txt(im, 568, 897, "+", 62, A, "en")
            txt(im, 780, 786, "새 요청", 43, M, alpha=u(t, 25.34, 25.73))
            txt(im, 780, 893, "도장만", 62, W, alpha=u(t, 25.59, 26.02))
            txt(im, 780, 978, "청록색으로", 62, T, alpha=u(t, 26.00, 26.47))
        txt(im, 532, 1359, "이전 대화는 보내지 않음", 47, M, "r")
    elif i == 9:
        head(im, t, "연속 편집 켜기", "주변은 최대한 유지", 29.3)
        focus(im, 1, u(t, 29.07, 30.84))
        txt(im, 532, 1364, "consistent_edit = true", 54, T, "mb")
    else:
        head(im, t, "정말 그대로일까?", "두 파일로 확인하기", 32.33)
        for j in range(2):
            project(im, sample(j + 1), 299 + j * 464, 908, 414, (1 - 2 * j) * 0.15)
            txt(im, 299 + j * 464, 1288, ["변경 전", "변경 후"][j], 47, [R, T][j])
        txt(im, 532, 1417, "공식 예시  ·  PNG 2장", 40, M, "r")


def pixel(im, t, i):
    if i == 11:
        head(im, t, "두 야간 포스터를", "같은 자리에", 35.2)
        q = u(t, 34.2, 35.94)
        v = u(t, 35.94, 37.62)
        for j in (1, 0):
            x = lerp(299 + 464 * j, 532 + (j - 0.5) * 190, q)
            y = lerp(908, 889 + (j - 0.5) * 410, q)
            project(
                im,
                sample(j + 1),
                lerp(x, 532, v),
                lerp(y, 889, v),
                lerp(414, 655, v),
                (1 - 2 * j) * 0.15 * (1 - q) - 0.25 * q * (1 - v),
                0.97 * q * (1 - v),
                0.08 * q * (1 - v),
                j * 75 * (1 - v),
            )
        txt(im, 532, 1406, "1,536 × 1,920    /    RGB", 45, M, "en")
    elif i == 12:
        head(im, t, "같은 좌표에서", "한 점만 확대", 38.32, G)
        proj = focus(im, u(t, 37.86, 39.07))
        x, y = proj(*POINT)
        if t > 38.3:
            r = 58 - 38 * u(t, 38.3, 39.25)
            circle(im, x, y, r, None, BG, 11)
            circle(im, x, y, r, None, G, 6)
        txt(im, 532, 1392, "x 1320     y 66", 48, G, "mb")
    else:
        if i == 13:
            head(im, t, "이 점의 빨강은", "얼마나 줄었을까?", 40.08, R)
        else:
            head(im, t, "세 색의 차이 중", "가장 큰 값", 44.40)
        for j, x in enumerate((312, 746)):
            D["values"][j]
            tile = (BEFORE, AFTER)[j][54:79, 1308:1333]
            size = round(lerp(316, 192, u(t, 39.92, 40.83)))
            paste(
                im,
                cv.resize(tile, (size, size), interpolation=cv.INTER_NEAREST),
                x - size / 2,
                647 - size / 2,
            )
            rectsize = size / 25
            box(
                im,
                x - rectsize / 2 - 3,
                647 - rectsize / 2 - 3,
                rectsize + 6,
                rectsize + 6,
                None,
                G,
                3,
            )
            txt(im, x, 462 if size > 260 else 505, ["변경 전", "변경 후"][j], 38, M)
        txt(im, 532, 643, "→", 60, M)
        for j, at in enumerate((40.15, 42.96, 43.57)):
            y = 892 + j * 133
            v = u(t, at, at + 0.28)
            if v <= 0:
                continue
            col = COLORS[j]
            txt(im, 115, y, "RGB"[j], 55, col, "en", alpha=v)
            txt(im, 291, y, D["values"][0][j], 75, W, "en", alpha=v)
            txt(im, 445, y, "→", 47, M, alpha=v)
            show = u(t, 41.12, 41.42) if j == 0 else v
            txt(im, 569, y, D["values"][1][j], 75, W, "en", alpha=show)
            line(im, (685, y - 38), (685, y + 38), EDGE, 3)
            txt(
                im,
                845,
                y,
                D["absDiff"][j],
                75,
                col,
                "en",
                alpha=u(t, 44.37 + 0.23 * j, 44.59 + 0.23 * j),
            )
        txt(im, 843, 790, "차이", 36, M, alpha=u(t, 44.08, 44.4))
        if t > 45.24:
            corners(im, 737, 835, 219, 114, G, 24, 5)
        txt(
            im,
            531,
            1372,
            "최댓값   " + str(D["maxDiff"]),
            72,
            G,
            alpha=u(t, 47.46, 47.74),
        )


def map_rgb(cut=0, pad=0):
    sl = np.s_[0:208, 1248:1536]
    a = AFTER[sl].astype(float)
    arr = (a * 0.28 + [5, 12, 24]).astype(np.uint8)
    m = (DIFF[sl] > cut) & outside(DIFF.shape, pad)[sl]
    arr[m] = [255, 211, 85]
    return arr


MAP0 = map_rgb()
MAP5 = map_rgb(5)


def map_frame(im, t, cut, pad, amount=1, marked=False):
    x, y = 82, 545
    w, h = 900, 650
    data = MAP5 if cut else MAP0
    if amount < 1:
        original = AFTER[:208, 1248:1536]
        data = cv.addWeighted(data, amount, original, 1 - amount, 0)
    if pad:
        data = data.copy()
        # Pixels behind the expanded measurement boundary no longer count.
        inside = np.s_[
            round(32 - pad) : round(176 + pad), round(32 - pad) : round(256 + pad)
        ]
        data[inside] = (
            AFTER[:208, 1248:][inside].astype(float) * 0.28 + [5, 12, 24]
        ).astype(np.uint8)
    paste(im, cv.resize(data, (w, h), interpolation=cv.INTER_NEAREST), x, y)
    scale = w / 288
    xa = x + (32 - pad) * scale
    ya = y + (32 - pad) * scale
    xb = x + (256 + pad) * scale
    yb = y + (176 + pad) * scale
    if pad > 0:
        corners(im, x + 100, y + 100, 700, 450, M, 26, 3)
    corners(im, xa, ya, xb - xa, yb - ya, A, 36, 6)
    if marked:
        p = x + 29 * scale, y + 102 * scale
        circle(im, *p, 40, None, G, 5)
        line(im, (p[0] + 40, p[1]), (371, p[1]), G, 3)
        txt(im, 407, p[1], "5픽셀", 56, G, "b", "l")


def outside_scene(im, t, i):
    if i == 16:
        head(im, t, "도장 둘레에", "측정선을 그립니다", 49.95)
        focus(im, 1, 1)
        v = u(t, 49.65, 51.29)
        pts = [(182, 664), (882, 664), (882, 1114), (182, 1114), (182, 664)]
        for j in range(4):
            a, b = map(np.array, pts[j : j + 2])
            k = max(0, min(1, v * 4 - j))
            if k:
                line(im, a, lerp(a, b, k), A, 5)
        txt(im, 532, 1383, "직접 정한 영역    224 × 144 px", 46, M)
    elif i in (17, 18, 19):
        limited = t >= 58.68
        if limited:
            head(im, t, "색 차이가 5를", "넘을 때만 세면?", 59.06, G)
        else:
            head(im, t, "선 밖에서 달라진", "픽셀은 몇 개일까?", 52.51)
        map_frame(im, t, 5 if limited else 0, 0, u(t, 52.04, 53.54), t >= 60.13)
        txt(
            im,
            532,
            476,
            "노란 점은 경계 밖의 변화",
            36,
            G,
            "r",
            alpha=u(t, 52.56, 53.25),
        )
        if limited:
            txt(
                im,
                533,
                1364,
                f"{count(0, 0):,}    →    {count(0, 5)} 픽셀",
                77,
                G,
                alpha=u(t, 60.03, 60.31),
            )
        elif i == 18 or i == 19:
            txt(im, 532, 1367, f"{count(0, 0):,} 픽셀", 91, G, alpha=u(t, 55.74, 56.02))
        else:
            txt(im, 532, 1364, "RGB 중 한 채널이라도 다르면 표시", 43, M, "r")
    elif i == 20:
        head(im, t, "다섯 점은 모두", "바로 옆에", 62.72, G)
        z = u(t, 61.96, 63.1)
        # Zoom to actual residuals on the left edge. Nearest-neighbour keeps cells discrete.
        span = 288 * (15 / 288) ** z
        scale = 900 / span
        center = lerp(np.array([1391.5, 103.5]), np.array([1278.5, 101.5]), z)
        tile = cv.warpAffine(
            MAP5,
            np.float32(
                [
                    [scale, 0, 449.5 - (center[0] - 1248) * scale],
                    [0, scale, 324.5 - center[1] * scale],
                ]
            ),
            (900, 650),
            flags=cv.INTER_NEAREST,
        )
        paste(im, tile, 82, 545)
        bound = 531.5 + (1279.5 - center[0]) * scale
        line(im, (bound, 545), (bound, 1194), A, 5)
        if z >= 0.98:
            for x, y, v in D["over5"]:
                txt(
                    im,
                    531.5 + (x - center[0]) * scale,
                    869.5 + (y - center[1]) * scale,
                    v,
                    34,
                    BG,
                    "en",
                )
        txt(im, 531, 1371, "칸 안의 숫자  ·  최대 채널 차이", 42, M, "r")
    elif i in (21, 22):
        head(im, t, "측정선을 사방으로", "16픽셀 넓히면", 67.4)
        pad = 16 * u(t, 67.46, 69.26)
        map_frame(im, t, 0, pad)
        txt(im, 532, 482, "다시 1만 달라도 표시", 38, M, "r")
        if i == 21:
            txt(im, 532, 1368, "바깥의 변화만 셉니다", 51, M)
        else:
            txt(
                im,
                532,
                1368,
                f"{count(0, 0):,}    →    {count(16, 0)} 픽셀",
                81,
                T,
                alpha=u(t, 70.69, 71.09),
            )


def end_scene(im, t, i):
    if i in (23, 24):
        head(im, t, "도장만 바꿔도", "주변이 달라졌어요", 74.34, G)
        focus(im, 1, u(t, 73.12, 75.52))
        if t >= 75.54:
            corners(im, 182, 664, 700, 450, A, 32, 6)
            corners(im, 132, 614, 800, 550, T, 41, 5)
        if t < 76.48:
            txt(im, 532, 1380, "처음의 측정선과 16픽셀 여백", 46, M)
        else:
            txt(im, 532, 1380, "공개 예시 한 쌍에서 확인한 결과", 46, M)
    else:
        head(im, t, "상품 사진이라면", "무엇을 지켜야 할까?", 79.75)
        fruit = fruit_photo()
        tile = fruit.copy()
        label = "국내산"
        if t > 84.17:
            # An annotated, synthetic price card, not a generated model output.
            line(tile, (17, 484), (845, 484), EDGE, 2)
        txt(tile, 49, 558, "딸기     500 g", 54, BG, "b", "l")
        txt(tile, 49, 672, label, 55, BG, "b", "l")
        txt(tile, 812, 658, "8,900원", 86, BG, "b", "r")
        if 80.47 < t <= 81.45:
            corners(tile, 447, 580, 388, 164, "#d44a27", 26, 6)
        if 81.45 < t:
            corners(tile, 23, 606, 214, 131, "#087d78", 26, 6)
        if 82.42 < t:
            corners(tile, 447, 580, 388, 164, "#d44a27", 26, 6)
        im.paste(tile, (101, 483))
        if t > 84.17:
            v = u(t, 84.25, 86.01)
            line(im, (107 + 846 * v, 485), (107 + 846 * v, 1250), A, 6)
        txt(
            im,
            530,
            1350,
            "가격표와 원산지 대조" if t > 84.13 else "설명용 상품 카드",
            55,
            T,
        )
        txt(im, 530, 1435, "상품 정보는 가상 예시", 35, M, "r")


@lru_cache(1)
def fruit_photo():
    im = Image.new("RGB", (862, 770), "#fff6e6")
    crop = Image.open(HERE.parent / "produce-lab/strawberry.jpg").convert("RGB")
    w, h = crop.size
    crop = crop.crop((0, h // 2 - round(w * 0.28), w, h // 2 + round(w * 0.28)))
    im.paste(crop.resize((862, 484), Image.Resampling.LANCZOS))
    return im


def frame(t):
    i = next((j for j, q in enumerate(C) if t < q["until"]), len(C) - 1)
    im = BASE.copy()
    [opener, input_scene, second, pixel, outside_scene, outside_scene, end_scene][
        C[i]["scene"]
    ](im, t, i)
    footer(im, t, i)
    return im


def proof():
    board = Image.new("RGB", (6 * 244, 5 * 434))
    for j, t in enumerate(
        [
            0.42,
            2.41,
            4.24,
            6.62,
            10.73,
            14.59,
            16.85,
            18.49,
            20.79,
            23.46,
            26.84,
            30.8,
            33,
            35.9,
            39.15,
            41.93,
            44.4,
            48,
            51.61,
            54.66,
            56.56,
            61.09,
            63.57,
            65.69,
            68.53,
            71.96,
            75.61,
            78.14,
            83.29,
            86.44,
        ]
    ):
        board.paste(
            frame(t).resize((244, 434), Image.Resampling.LANCZOS),
            (j % 6 * 244, j // 6 * 434),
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
            if n == 12:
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
