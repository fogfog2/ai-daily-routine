"""Weight Space Programming. A single readout weight and a price sticker."""

import itertools
import json
import math
import shutil
import subprocess
import sys
from math import sin

import av
import numpy as np
from graphics import (
    BLUE,
    DATA,
    FULL,
    HERE,
    OUT,
    RED,
    TOUCH,
    WORK,
    D,
    answer,
    centers,
    paste,
    photo,
    sliding,
    sweep,
    view,
)
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image, ImageDraw
from scenes import BAND, CENTERS, TAG

sys.path.insert(0, str(HERE.parent / "sensor-lab"))
from ink import arrow, circle, glyph, line

C = json.loads((WORK / "timeline.json").read_text("utf8"))
FPS = 24
END = C[-1]["until"]
BG = "#050a12"
W = "#f8faff"
A = "#4be7ce"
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
    txt(im, 157, 109, "AI CONCEPTS", 36, W, "en", "l")
    txt(im, 969, 108, "WSP    /    LAB  01", 30, M, "mb", "r")
    line(im, (82, 155), (970, 155), EDGE, 4)
    return im


BASE = scene()
# Reveal values in both the graphic and the subtitle at the spoken beat.
splits = {
    0: ("몇", 1.42),
    2: ("여섯", 5.38),
    5: ("덩어리를", 13.4),
    7: ("한 알", 17.16),
    8: ("같은", 20.46),
    10: ("다섯,", 26.84),
    11: ("여섯", 29.33),
    12: ("멀쩡한", 32.92),
    13: ("똑같이", 37.38),
    14: ("어떤", 40.49),
    15: ("계산이", 43.9),
    16: ("가중치를", 48.38),
    17: ("직접", 52.67),
    19: ("빨간", 56.91),
    20: ("위쪽", 60.13),
    21: ("0이", 63.34),
    23: ("−1로", 69.02),
    24: ("여섯에서", 72.07),
    25: ("그대로", 76.37),
    26: ("갈라졌습니다.", 79.08),
    27: ("열여덟", 82.65),
    28: ("열두", 85.48),
    29: ("여섯", 88.31),
    30: ("열여덟", 91.92),
    31: ("따로", 96.4),
    32: ("겹쳐", 100.47),
    33: ("다섯", 103.97),
    34: ("여섯", 106.57),
    35: ("가격표를", 109.53),
    36: ("서로", 112.63),
    37: ("바로", 116.07),
    38: ("가중치", 118.98),
    39: ("덩어리를", 122.69),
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
    src = "Weight Space Programming"
    badge = "원 연구   ·   Takehi" if 14 <= i <= 16 else "합성 팩   ·   직접 계산"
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


def tag(im, x, y, s, col=A, width=275):
    roundbox(im, x - width / 2, y - 40, width, 80, 40, DARK, col, 3)
    txt(im, x, y - 1, s, 41, col, width=width - 38)


def ring(im, x, y, r, t, c=G):
    circle(im, x, y, r + 8 * sin(4 * t), None, c, 6)
    circle(im, x, y, r + 16 + 8 * sin(4 * t), None, c, 2)


def dots(im, name, n, t, mark=False):
    for j, (x, y) in enumerate(centers(name)[:n]):
        c = G if y < BAND else W
        circle(im, x + 120, y + 470, 42, BG, c, 4)
        txt(im, x + 120, y + 470, j + 1, 52, c, "en")
    if mark:
        ring(im, 120 + TAG[0], 470 + TAG[1], 88, t)


def opening(im, t, i):
    if i < 4:
        if t < 5.38:
            head(im, t, "방울토마토,", "몇 알 보이세요?")
        else:
            head(im, t, "다섯 알인데", f"왜 {answer(RED, 'base')}알일까?", 5.38, G)
        # Dolly into the registered measurement view before adding pointers.
        w = round(910 - 70 * u(t, 0, 2.52))
        paste(im, photo(RED, False, w), 540, 830)
        n = sum(t >= v for v in [2.7, 3, 3.29, 3.56, 3.91])
        for j, (x, y) in enumerate(CENTERS[:n]):
            circle(im, x + 120, y + 470, 117, None, A, 6)
            circle(im, x + 38, y + 391, 37, A)
            txt(im, x + 38, y + 391, j + 1, 46, BG, "en")
        if t < 2.7:
            txt(im, 540, 1356, "한 팩에 최대 여섯 알", 46, M)
        if t >= 3.91:
            tag(im, 311, 1355, "눈으로 센 수   " + str(DATA[RED]["truth"]), A, 395)
        if t >= 5.38:
            tag(im, 762, 1355, "검사기   " + str(answer(RED, "base")), G, 365)
    elif i <= 7:
        head(
            im,
            t,
            "검사기의 눈에는",
            "빨간 덩어리만" if i < 6 else "맨 위에 하나 더",
            10 if i < 6 else 15.25,
        )
        paste(im, sweep(RED, u(t, 9.05, 11.03) * (1 - u(t, 16.31, 16.9))), 540, 830)
        n = sum(t >= v for v in [12.26, 12.7, 13.14, 13.58, 14.02, 15.65])
        dots(im, RED, n, t, t >= 15.21)
        if i == 7:
            txt(
                im, 540, 1355, "여섯 번째는 빨간 가격표", 59, G, alpha=u(t, 16.42, 16.8)
            )
        else:
            txt(im, 540, 1355, "서로 닿은 빨간 픽셀을 한 덩어리로", 46, M)
    else:
        head(im, t, "가격표 색만", "바꿔 보면?")
        k = u(t, 18.97, 19.68)
        paste(im, Image.blend(view(RED), view(BLUE), k), 540, 830)
        ring(im, 819, 574, 88, t, "#76bdff")
        if t >= 21.15:
            dots(im, BLUE, len(centers(BLUE)), t)
        txt(im, 420, 1355, answer(RED, "base"), 100, G, "en")
        arrow(im, (484, 1355), (592, 1355), M, 5, 25)
        txt(im, 665, 1355, answer(BLUE, "base") if t >= 21.15 else "?", 100, A, "en")


def compare(im, t, i):
    fixed = i >= 24
    if fixed:
        head(im, t, "위에서 센 만큼", "골라서 빼면")
    elif i < 13:
        head(im, t, "무조건 하나씩", "빼면 될까요?", color=G)
    else:
        head(im, t, "둘 다 6인데", "정답이 다르다", 35.91, G)
    for j, name in enumerate([RED, FULL]):
        start = ([70.2, 74] if fixed else [22.96, 27.98])[j]
        if t < start:
            if j == 1:
                txt(
                    im,
                    540,
                    1177,
                    "다른 팩에서도 맞을까요?",
                    45,
                    M,
                    alpha=u(t, start - 1.43, start - 0.96),
                )
            continue
        y = 688 + 506 * j
        paste(im, photo(name, False, 455), 317, y)
        all_red, band = DATA[name]["x"]
        off = band if fixed else 1
        right = 785
        truth = DATA[name]["truth"]
        method = "patch" if fixed else "bias"
        a = answer(name, method)
        col = A if a == truth else R
        txt(im, right, y - 134, ("빨간 가격표", "가격표 없음")[j], 44, W)
        if fixed and t >= start + 0.44:
            roundbox(im, 95, y - 188, 441, 94, 20, None, G, 4)
        first = ([72.07, 75.32] if fixed else [25.27, 31.53])[j]
        show = ([73.48, 76.37] if fixed else [26.84, 33.83])[j]
        if t < first:
            txt(im, right, y - 6, "?", 108, M)
        else:
            txt(im, right, y - 27, f"{all_red} − {off}", 74, G)
        if t >= show:
            txt(im, right, y + 81, f"= {a}", 93, col, alpha=u(t, show, show + 0.18))
            txt(
                im,
                right,
                y + 171,
                f"실제 {truth}알   ·   " + ("정답" if a == truth else "오답"),
                38,
                col,
            )
    line(im, (89, 947), (980, 947), EDGE, 3)


def machine(im, t, i):
    if i < 18:
        head(im, t, "신경망의 숫자를", "직접 고친다면?")
        txt(im, 540, 547, "WSP", 107, A, "en")
        txt(im, 540, 658, "Weight Space Programming", 47, W, "en")
        # A schematic network opening onto its final two weights.
        layers = [[614, 776, 938, 1100], [715, 929, 1143], [801, 1057], [929]]
        for j in range(3):
            for a in layers[j]:
                for b in layers[j + 1]:
                    p = (163 + j * 250, a + 197)
                    q = (p[0] + 250, b + 197)
                    line(im, p, q, EDGE, 5)
                    f = (t * 0.66 + j * 0.39 + a * 0.011 + b * 0.004) % 1
                    circle(
                        im, p[0] + f * 250, p[1] + f * (b - a), 7, A if j == 2 else M
                    )
        for j, l in enumerate(layers):
            for y in l:
                circle(im, 163 + j * 250, y + 197, 28, DARK, A if j == 2 else M, 5)
        if t > 42:
            for j, v in enumerate(D["base"]["weights"]):
                x, y = 780, 1060 + 133 * j
                circle(im, x, y, 50, DARK, [A, G][j], 4)
                txt(im, x, y, v, 54, [A, G][j], "en")
        if i == 16:
            txt(im, 540, 1427, "원 연구    /    언어 모델이 가중치를 수정", 43, G)
        elif i == 17:
            txt(im, 540, 1427, "이번 실험    /    사람이 마지막 층을 수정", 43, A)
        else:
            txt(im, 540, 1427, "가중치가 정하는 계산   ·   개념도", 42, M)
        return
    head(
        im,
        t,
        *[
            ("두 곳에서", "따로 세기"),
            ("위에서도 셌는데", "쓰지 않는 이유"),
            ("다시 학습하지 않고", "가중치 하나만"),
        ][0 if i < 21 else 1 if i < 23 else 2],
    )
    k = u(t, 55.42, 56.35)
    paste(im, sweep(RED, k).resize((700, 600)), 540, 775)
    if i >= 20:
        roundbox(im, 192, 477, 696, 155, 29, None, G, 6)
        ring(im, 772, 562, 72, t)
    line(im, (538, 1124), (538, 1230), EDGE, 3)
    line(im, (538, 1368), (538, 1442), EDGE, 3)
    txt(im, 538, 1301, "+", 58, M)
    for j, (x, c, title) in enumerate([(310, A, "화면 전체"), (764, G, "위쪽 띠")]):
        txt(im, x, 1174, title, 44, c)
        on = t >= [57.48, 60.84][j]
        txt(im, x - 92, 1301, DATA[RED]["x"][j] if on else "?", 89, W, "en")
        txt(im, x - 2, 1301, "×", 62, M)
        after = t >= 69.02
        weight = D["patch" if after else "base"]["weights"][j]
        if j == 1 and t < 63.34:
            txt(im, x + 116, 1301, "?", 78, G)
        if j == 0 or t >= 63.34:
            if j == 1:
                roundbox(im, x + 46, 1241, 139, 120, 25, A if after else G)
            txt(im, x + 116, 1301, str(weight).replace("-", "−"), 78, BG if j else W)
        if j == 0:
            txt(im, x, 1426, "고정", 39, M)
        elif t >= 63.34:
            txt(
                im,
                x,
                1426,
                "하나 빼기" if after else "반영 안 됨",
                39,
                A if after else G,
            )


def trials(im, t, i):
    methods = ["base", "bias", "patch", "post"]
    titles = [
        "원래 검사기",
        "무조건 하나 빼기",
        "가중치 하나 편집",
        "출력에서 따로 빼기",
    ]
    j = max(0, i - 28)
    method = methods[j]
    show = t >= [85.48, 88.31, 91.92, 97.46][j]
    head(
        im,
        t,
        "같은 18장으로" if t > 82.65 else "수량과 가격표,",
        "다시 세면?"
        if i == 27 and t > 82.65
        else "배치를 바꿔 보기"
        if i == 27
        else titles[j],
    )
    for a, l in enumerate(["배치 A", "배치 B"]):
        txt(im, 342 + 436 * a, 532, l, 42, W)
        for b in range(3):
            txt(im, 197 + 436 * a + 145 * b, 628, f"{4 + b}알", 36, M)
    rows = {z["id"]: z for z in D[method]["rows"]}
    for n, color in enumerate(["none", "blue", "red"]):
        y = 767 + 181 * n
        txt(im, 84, y, ["없음", "파랑", "빨강"][n], 32, M)
        for col in range(6):
            name = f"{'AB'[col // 3]}-{col % 3 + 4}-{color}"
            x = 197 + 145 * col
            if t < 80.42 + 0.096 * (6 * n + col):
                continue
            paste(im, photo(name, False, 130), x, y)
            if show:
                ok = rows[name]["correct"]
                mark = A if ok else R
                roundbox(im, x - 65, y - 56, 130, 112, 10, None, mark, 4)
                circle(im, x + 37, y + 43, 29, mark)
                txt(im, x + 37, y + 43, "○" if ok else "×", 40, BG)
    txt(
        im,
        543,
        1255,
        "○  정답          ×  오답"
        if show
        else "가격표 3종    ×    수량 3종    ×    배치 2종",
        40,
        M,
    )
    if show:
        txt(im, 540, 1386, f"{D[method]['hits']} / 18", 105, A if j >= 2 else G, "en")
    else:
        txt(im, 540, 1386, "몇 장을 맞힐까요?", 56, G)


def failure(im, t, i):
    if i <= 36:
        if i <= 33:
            head(im, t, "그런데 두 알이", "겹친다면?", color=G)
        elif i == 34:
            head(im, t, "원래 검사기는", "왜 맞혔을까?", 106.57, G)
        else:
            head(im, t, "틀린 계산이", "두 번 겹쳤다", color=G)
        k = u(t, 100.18, 101.47)
        wipe = u(t, 102.25, 103.11)
        paste(im, sliding(k) if k < 1 else sweep(TOUCH, wipe), 540, 830)
        if t > 101.24:
            roundbox(im, 421, 885, 393, 269, 82, None, G, 6)
        if i == 32 or t < 103.97:
            txt(im, 540, 1340, "실제 수량    6알", 60, W)
        elif i <= 34:
            tag(
                im, 307, 1342, "편집 후   " + str(answer(TOUCH, "patch")) + "알", R, 385
            )
            if t >= 106.57:
                tag(
                    im, 765, 1342, "원래   " + str(answer(TOUCH, "base")) + "알", A, 385
                )
        else:
            circle(im, 620, 1020, 68, DARK, G, 3)
            txt(im, 620, 1020, "−1", 78, W)
            if t >= 109.53:
                ring(im, 819, 574, 88, t)
                txt(im, 628, 577, "+1", 71, G)
            txt(
                im,
                540,
                1338,
                "두 알이 한 덩어리"
                if t < 109.53
                else "겹침  −1     가격표  +1"
                if t < 112.63
                else "6  −  1  +  1  =  6",
                70,
                W,
            )
    elif i < 39:
        head(im, t, "여섯 번째의 정체", "빨간 가격표", 116.07)
        paste(im, view(RED), 540, 830)
        if t > 115.62:
            ring(im, 819, 574, 89, t)
        if i == 37:
            txt(
                im,
                540,
                1344,
                "위쪽 띠에만 붙는 빨간 원",
                53,
                G,
                alpha=u(t, 116.07, 116.32),
            )
        else:
            dots(im, RED, 5, t)
            txt(im, 540, 1344, "6  −  1  =  " + str(answer(RED, "patch")), 89, A)
    else:
        head(im, t, "겹친 두 알은", "어디서 나눌까?")
        rect = (305, 432, 675, 677)
        for j, mask in enumerate([False, True]):
            paste(
                im, view(TOUCH, mask).crop(rect).resize((557, 387)), 396, 699 + 440 * j
            )
            txt(im, 828, 666 + 440 * j, ["토마토", "빨간 영역"][j], 43, M)
            txt(im, 828, 758 + 440 * j, ["두 알", "한 덩어리"][j], 51, [W, G][j])
        txt(
            im,
            540,
            1440,
            "겹침 6장 중 편집 후 정답 " + str(D["patch"]["stress"]) + "장",
            45,
            G,
            alpha=u(t, 122.12, 122.5),
        )


def content(im, t, i):
    if i < 9:
        opening(im, t, i)
    elif 9 <= i < 14 or 24 <= i < 27:
        compare(im, t, i)
    elif i < 24:
        machine(im, t, i)
    elif i < 32:
        trials(im, t, i)
    else:
        failure(im, t, i)


def frame(t):
    i = next((j for j, q in enumerate(C) if t < q["until"]), len(C) - 1)
    im = BASE.copy()
    content(im, t, i)
    footer(im, t, i)
    return im


def proof():
    board = Image.new("RGB", (6 * 181, 7 * 322))
    for j, q in enumerate(C):
        t = q["end"] - 0.09
        board.paste(
            frame(t).resize((181, 322), Image.Resampling.LANCZOS),
            (j % 6 * 181, j // 6 * 322),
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
