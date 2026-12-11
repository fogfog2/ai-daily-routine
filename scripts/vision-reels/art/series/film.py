"""Render the 34–55 lessons at the ViT lesson's size, frame rate and voice settings."""

import math
import shutil
import subprocess
import time
from functools import cache, lru_cache

import av
from PIL import Image, ImageDraw, ImageFont
from series import STUDIO, get, read

PROFILE = read(STUDIO / "narration-profile.json")
FPS = 24
BG = "#0B1921"
PANEL = "#122732"
L = "#304954"
D = "#1C3642"
I = "#F2F8F9"
A = "#7DE7CD"
B = "#FFCC80"
C = "#8FBCFF"
R = "#FF917D"
M = "#AEC4CF"
PURPLE = "#CBA8FF"
PHOTO = Image.open(STUDIO / "art/gradcam/input.png").convert("RGB")
PICS = [
    PHOTO,
    *(
        Image.open(STUDIO / f"prep-34-43/filter-{i}.png").convert("RGB")
        for i in range(2)
    ),
    PHOTO.crop((0, 0, 224, 224)),
    PHOTO.crop((224, 0, 448, 224)),
    PHOTO.crop((10, 12, 203, 205)),
    PHOTO.crop((42, 60, 105, 123)),
    PHOTO.crop((86, 136, 156, 206)),
]


@cache
def font(sz):
    return ImageFont.truetype("malgunbd.ttf", sz)


@lru_cache(4096)
def label(st, sz, col, w):
    while font(sz).getlength(st) > w:
        sz -= 1
    assert sz >= 16, (st, sz, w)
    f = font(sz)
    tile = Image.new("RGBA", (math.ceil(f.getlength(st)) + 6, 2 * sz + 8))
    ImageDraw.Draw(tile).text(
        (tile.width // 2, tile.height // 2), st, font=f, fill=col, anchor="mm"
    )
    return tile


def t(x, y, st, sz=28, col=I, w=610, anchor="m"):
    tile = label(str(st).replace("−", "-"), sz, col, w)
    dx = {"m": tile.width / 2, "l": 2, "r": tile.width - 2}[anchor]
    left, top = round(x - dx), round(y - tile.height / 2)
    assert left >= 0 and left + tile.width <= 720, (st, left, tile.width)
    im.paste(tile, (left, top), tile)


def rect(x, y, w, h, c=L, fill=PANEL, r=14, lw=2):
    d.rounded_rectangle((x, y, x + w, y + h), r, fill=fill, outline=c, width=lw)


def line(x, y, xx, yy, c=L, lw=4):
    d.line((x, y, xx, yy), fill=c, width=lw)


def dot(x, y, c=A, r=10):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def arrow(x, y, xx, yy, c=A, w=5):
    a = math.atan2(yy - y, xx - x)
    line(x, y, xx, yy, c, w)
    d.polygon(
        [
            (xx, yy),
            *(
                (xx - 17 * math.cos(a + z), yy - 17 * math.sin(a + z))
                for z in [-0.49, 0.49]
            ),
        ],
        fill=c,
    )


def travel(x, y, xx, yy, c=A):
    arrow(x, y, xx, yy, c)
    dot(x + (xx - x) * u, y + (yy - y) * u, I, 7)


def chip(x, y, st, c=A, w=166, h=70, sz=27):
    rect(x - w / 2, y - h / 2, w, h, c, PANEL, 12, 3)
    t(x, y, st, sz, c, w - 18)


def steps(*items, y=759, sel=None):
    sel = k if sel is None else sel
    for j, item in enumerate(items):
        x = 154 + 206 * j
        chip(x, y, item, A if sel == j else M, 174, 72, 26)
        if j:
            t(x - 103, y, "→", 23, A if j == sel else L)


def bars(
    names,
    vals,
    top,
    scale=1,
    colors=(A, B, C),
    suffix="",
    step=88,
    fmt=".2f",
    grow=True,
):
    for j, (nm, v) in enumerate(zip(names, vals)):
        c = colors[j % len(colors)]
        y = top + step * j
        t(58, y, nm, 27, I, 144, "l")
        line(215, y, 518, y, L, 18)
        line(215, y, 215 + 303 * v / scale * (u if grow else 1), y, c, 18)
        t(661, y, format(v, fmt) + suffix, 30, c, 134, "r")


def axis(x, y, w, num):
    line(x, y, x + w, y, M, 3)
    for j in range(num + 1):
        xp = x + w * j / num
        line(xp, y - 9, xp, y + 9, M, 3)


def grid(x, y, cols, rows, size):
    for i in range(cols + 1):
        line(x + i * size, y, x + i * size, y + rows * size, L, 2)
    for i in range(rows + 1):
        line(x, y + i * size, x + cols * size, y + i * size, L, 2)


def matrix(x, y, arr, w, h, colors=None, sz=29):
    for j, row in enumerate(arr):
        for m, v in enumerate(row):
            color = colors(j, m, v) if colors else A
            if isinstance(color, tuple):
                c, b = color
            else:
                c, b = color, PANEL
            rect(x + m * w + 3, y + j * h + 3, w - 6, h - 6, c, b, 8)
            t(x + (m + 0.5) * w, y + (j + 0.5) * h, v, sz, c, w - 14)


@lru_cache(44)
def pic(i, w):
    return PICS[i].resize(
        (w, round(w * PICS[i].height / PICS[i].width)), Image.Resampling.LANCZOS
    )


def photo(i, x, y, w):
    a = pic(i, w)
    im.paste(a, (round(x - w / 2), round(y - a.height / 2)))


def cup(x, y, c=A, size=1, swap=False):
    z = size
    rect(
        x + (-87 if swap else 35) * z,
        y - 31 * z,
        52 * z,
        62 * z,
        c,
        None,
        round(17 * z),
        round(10 * z),
    )
    d.polygon(
        [
            (x - 60 * z, y - 51 * z),
            (x + 60 * z, y - 51 * z),
            (x + 46 * z, y + 54 * z),
            (x - 46 * z, y + 54 * z),
        ],
        fill=c,
    )
    d.ellipse((x - 60 * z, y - 69 * z, x + 60 * z, y - 33 * z), fill=I)
    d.ellipse((x - 50 * z, y - 64 * z, x + 50 * z, y - 38 * z), fill="#7E422D")
    line(x - 70 * z, y + 64 * z, x + 70 * z, y + 64 * z, M, max(2, round(5 * z)))


def vision():
    if n == 34:
        if s in [0, 1, 3]:
            photo(0, 360, 405, 616)
            xa, ya = 462, 542
            if s == 3:
                xa, ya = 70 + 2.75 * int(208 * f) % 554, 297 + 45 * k
            if s or k:
                r = 54 - 41 * u if s == 0 and k == 1 else 13
                rect(xa - r, ya - r, r * 2, r * 2, B, None, 1, 4)
            if s == 1:
                for j, col in enumerate((R, A, C)):
                    x = 155 + j * 205
                    line(xa, ya + 15, x, 605, col, 2)
                    crop = PHOTO.crop((295, 209, 302, 216)).getchannel(j)
                    for row in range(7):
                        for m in range(7):
                            g = crop.getpixel((m, row))
                            color = tuple((g if q == j else 24) for q in range(3))
                            rect(
                                x - 70 + 20 * m, 605 + 20 * row, 18, 18, None, color, 0
                            )
                    t(x, 780, ["빨강", "초록", "파랑"][j], 24, col)
            elif s == 3:
                photo(1, 360, 683, 360)
                rect(180, 593, 360, max(2, round(180 * f)), B, None, 1, 3)
            else:
                steps("입력 사진", "관심 영역", "특징 추출", y=690)
        elif s == 2:
            t(360, 270, "작은 곱셈 예시  ·  두 자리만 표시", 26, M)
            matrix(
                110,
                333,
                [["입력", 2, 3], ["가중치", "+1", "−1"], ["곱한 값", "+2", "−3"]],
                167,
                80,
                lambda a, b, v: [I, B, A][a] if k >= 1 or a < 2 else L,
            )
            travel(360, 590, 360, 658)
            chip(
                360,
                731,
                "2 × 1  +  3 × (−1)  =  −1" if k else "각 위치의 가중치",
                B,
                502,
                92,
                34,
            )
        elif s == 4:
            for j in range(2):
                y = 351 + j * 267
                photo(1 + j, 252, y, 384)
                c = [C, B][j]
                rect(60 + 255 - 10, y + 85 - 10, 20, 20, I, None, 1, 3)
                t(558, y - 38, f"필터 {j}", 27, M)
                t(558, y + 25, f"{a['values'][j]:+.2f}", 44, c)
                if k == j or k == 2:
                    rect(54, y - 102, 396, 204, c, None, 2, 4)
            t(360, 774, "두 지도의 107행 150열", 27, I)
        else:
            for j in range(8):
                for m in range(8):
                    rect(
                        191 + 43 * m,
                        248 + 43 * j,
                        36,
                        36,
                        None,
                        (A, C, B)[(m + j) % 3]
                        if j * 8 + m <= 63 * (u if k == 0 else 1)
                        else L,
                        4,
                    )
            t(360, 635, "64채널  ·  112행 × 224열", 30, A)
            steps("특징 지도", "여러 층", "분류 점수")
    if n == 35:
        if s in [0, 5]:
            photo(0, 360, 351, 432)
            for j in range(2):
                x = 205 + 310 * j
                travel(360, 468, x, 538, [A, B][j])
                chip(x, 600, ["합성곱 → 정규화", "합친 합성곱"][j], [A, B][j], 268)
                t(
                    x,
                    717,
                    f"{a[['separate', 'fused'][j]]:.7f}"
                    if s
                    else "출력 " + ("A" if not j else "B"),
                    34,
                    [A, B][j],
                )
            if s:
                t(360, 787, "전체 출력 비교  ·  64 × 112 × 224", 23, M)
        elif s in [1, 2]:
            t(360, 271, "한 채널의 분포 변화  ·  개념도", 26, M)
            for j in range(5):
                y = 337 + j * 65
                line(101, y, 619, y, L, 2)
                start = [-1.6, -0.7, 0, 0.8, 1.5][j]

                # Three phases for each transformation.
                seq = [
                    (465, 80),
                    (465, 80),
                    (360, 80),
                    (360, 110),
                    (360, 110),
                    (360, 62),
                    (445, 62),
                ]
                idx = k + (3 if s == 2 else 0)

                def coord(pair, start=start):
                    return pair[0] + start * pair[1]

                x0, x1 = map(coord, seq[idx : idx + 2])
                line(x0, y, x1, y, C, 5)
                dot(x0 + (x1 - x0) * u, y, A, 13)
            t(
                360,
                667,
                "(x − μ) / √(v + ε)" if s == 1 else "γ × 정규화한 값 + β",
                36,
                B,
            )
            steps(
                *(
                    ["채널별 값", "평균과 분산", "정규화"]
                    if s == 1
                    else ["기준 분포", "배율 적용", "위치 이동"]
                )
            )
        else:
            titles = (
                [
                    ("학습 통계", "평균 μ  ·  분산 v", "추론에서는 고정"),
                    ("채널 배율", "a = γ / √(v + ε)", "이동량  c = β − aμ"),
                    ("추론 계산", "a × x + c", "고정된 두 수"),
                ]
                if s == 3
                else [
                    ("합성곱", "W × x + b", "원래 계산"),
                    ("정규화까지", "a × (W × x + b) + c", "같은 배율로 전개"),
                    ("한 번에 실행", "W′ = aW     b′ = ab + c", "W′ × x + b′"),
                ]
            )
            for j, (name, formula, sub) in enumerate(titles):
                y = 300 + 202 * j
                col = A if j == k else M
                rect(63, y - 63, 594, 138, col)
                t(180, y - 11, name, 27, col, 204)
                t(456, y - 11, formula, 31, I, 338)
                t(360, y + 40, sub, 23, M)
                if j < 2:
                    travel(360, y + 79, 360, y + 132, col)
    if n == 36:
        if s in (1, 4):
            # A U-shaped encoder/decoder. Matching sizes are connected horizontally.
            cn = [A, B, C]
            for j in range(3):
                w = 118 - 28 * j
                x, y = 121 + j * 80, 347 + j * 170
                for xx in [x, 720 - x]:
                    rect(xx - w / 2, y - w / 2, w, w, cn[j], D, 4)
                    for m in range(3):
                        line(
                            xx - w * 0.31 + m * w * 0.3,
                            y - w * 0.32,
                            xx - w * 0.31 + m * w * 0.3,
                            y + w * 0.32,
                            cn[j],
                            5 if m == 0 else 2,
                        )
                if j < 2:
                    travel(x + 24, y + w / 2 + 4, x + 63, y + 165 - (w - 28) / 2, cn[j])
                    travel(
                        720 - x - 63,
                        y + 165 - (w - 28) / 2,
                        720 - x - 24,
                        y + w / 2 + 4,
                        B,
                    )
                    if s == 4:
                        travel(x + w / 2 + 5, y, 715 - x - w / 2, y, cn[j])
                        t(360, y - 30, "특징 연결", 22, cn[j])
                else:
                    travel(x + 38, y, 720 - x - 38, y, C)
            t(120, 240, "인코더", 26, A)
            t(598, 240, "디코더", 26, B)
            steps(
                *(
                    ["특징 추출", "크기 축소", "넓은 맥락"]
                    if s == 1
                    else ["원래 특징", "결합", "경계 구분"]
                ),
                y=789,
            )
            return
        for j in range(2):
            x = 203 + 314 * j
            c = [A, B][j]
            t(x, 256, ["입력 A", "입력 B"][j], 26, c)

            def mask(y, vals, cell, x=x, c=c):
                for row, rr in enumerate(vals):
                    for m, v in enumerate(rr):
                        rect(
                            x + cell * (m - len(rr) / 2) + 2,
                            y + cell * row + 2,
                            cell - 4,
                            cell - 4,
                            None,
                            c if v == 1 else "#55717F" if v else L,
                            5,
                        )
                        if v == 0.5:
                            t(x + cell * (m - 0.5), y + cell * (row + 0.5), "0.5", 27)

            mask(294, a["input"][j], 52)
            if s in (1, 2):
                rect(x - 104 + 104 * (k % 2), 294, 104, 104, I, None, 4, 4)
            if s == 0:
                rect(x - 104 + 52 * j, 294, 52, max(5, int(208 * f)), I, None, 2, 4)
                t(x, 562, ["첫 번째 열", "두 번째 열"][j], 27, c)
                chip(x, 700, "선 위치 찾기", c, 224)
            elif s < 4:
                travel(x, 515, x, 570, c)
                mask(
                    584,
                    a["pooled"][j] if s != 3 else [[0.5, 0.5, 0, 0]] * 4,
                    93 if s != 3 else 47,
                )
            else:
                travel(x - 60, 511, x - 60, 578, c)
                mask(595, a["input"][j], 43)
                line(x + 107, 392, x + 127, 392, c)
                travel(x + 127, 392, x + 127, 667, c)
                arrow(x + 127, 667, x + 90, 667, c)
        if s >= 4:
            t(360, 808, "가로 연결로 전달한 위치 단서  ·  도식", 23, M)


def frame(item, cue, sec, duration):
    global im, d, n, s, k, u, f, a
    n = item["n"]
    a = item["data"]
    s = cue["scene"]
    k = cue["index"]
    im = Image.new("RGB", (720, 1280), BG)
    d = ImageDraw.Draw(im)
    p = max(0, min(1, (sec - cue["start"]) / (cue["end"] - cue["start"])))
    u = p * p * (3 - 2 * p)
    f = (k + u) / 3
    t(46, 58, item["name"], 27, A, 451, "l")
    t(674, 58, f"{s + 1:02} / 06", 24, M, 145, "r")
    for j in range(6):
        x = 46 + 106 * j
        line(x, 100, x + 97, 100, L, 4)
        if j <= s:
            line(x, 100, x + 97 * (f if j == s else 1), 100, A, 4)
    t(46, 160, cue["title"], 42, I, 625, "l")
    if n <= 36:
        vision()
    elif n <= 40:
        quant()
    elif n <= 43:
        retrieval()
    elif n <= 48:
        detect()
    elif n <= 51:
        geometry()
    else:
        learning()
    t(360, 877, item["story"][s]["focus"], 32, B, 618)
    note = (
        "ResNet-18  ·  실제 모델 출력"
        if n <= 35 and s in ([4] if n == 34 else [5])
        else "원리 설명용 예시"
    )
    t(360, 942, note, 22, M)
    line(46, 986, 674, 986, L, 2)
    words = cue["text"].split()
    for size in range(34, 26, -1):
        lines = []
        for word in words:
            if not lines or font(size).getlength(lines[-1] + " " + word) > 623:
                lines.append(word)
            else:
                lines[-1] += " " + word
        if len(lines) <= 4:
            break
    assert len(lines) <= 4, (n, lines)
    for j, v in enumerate(lines):
        t(46, 1034 + 48 * j, v, size, I, 625, "l")
    line(46, 1230, 674, 1230, L, 5)
    line(46, 1230, 46 + round(628 * sec / duration), 1230, A, 5)
    return im


def render(n, proof=False):
    item = get(n)
    work = item["work"]
    target = item["out"]
    cues = read(work / "timeline.json")
    assert [l[-1] for row in item["story"] for l in row["lines"]] == [
        cue["text"] for cue in cues
    ]
    duration = cues[-1]["until"]
    assert duration > 60
    sheet = Image.new("RGB", (6 * 216, 3 * 384))
    for cue in cues:
        still = frame(item, cue, 0.25 * cue["start"] + 0.75 * cue["end"], duration)
        sheet.paste(still.resize((216, 384)), (216 * cue["scene"], 384 * cue["index"]))
    sheet.save(work / "check.jpg", quality=89)
    if proof:
        return
    target.mkdir(exist_ok=True, parents=True)
    start = time.monotonic()
    print("Rendering", n, round(duration, 1), flush=True)
    with av.open(str(work / "silent.mp4"), "w") as mov:
        stream = mov.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = 720, 1280, "yuv420p"
        stream.options = {"crf": "18", "preset": "veryfast", "threads": "3"}
        idx = 0
        for j in range(math.ceil(duration * FPS)):
            sec = j / FPS
            if sec >= cues[idx]["until"]:
                idx += 1
            image = frame(item, cues[idx], sec, duration)
            for packet in stream.encode(av.VideoFrame.from_image(image)):
                mov.mux(packet)
        for packet in stream.encode():
            mov.mux(packet)
    mix_audio(n)
    frame(item, cues[0], cues[0]["end"] * 0.85, duration).save(
        target / "overview.preview.jpg", quality=92
    )
    for name in ("ko.vtt", "script.txt"):
        shutil.copyfile(work / name, target / name)
    print("Finished", n, round(time.monotonic() - start, 1), flush=True)


def quant():
    if n == 37:
        if s == 0:
            photo(3, 360, 350, 232)
            for j, (count, col) in enumerate([(32, C), (8, B)]):
                y = 547 + j * 93
                t(61, y, str(count) + "비트", 27, col, 137, "l")
                for m in range(count):
                    rect(
                        198 + m * 14,
                        y - 23,
                        10,
                        46,
                        None,
                        col if m < count * (u if k == j else 1) else L,
                        2,
                    )
            t(360, 753, "가중치 하나의 저장 크기", 28, M)
        elif s in [1, 2, 4]:
            small = s == 4
            step = (0.12 if small else 12) / 127
            cnt = 12 if not small else 48
            t(360, 260, "정수 번호와 실수 값" if s == 1 else "두 필터의 가중치", 28, M)
            if s == 1:
                axis(84, 364, 552, 16)
                for j, v in enumerate(["-127", "0", "127"]):
                    t(84 + 276 * j, 316, v, 26, B)
                t(360, 442, "0 근처 확대", 25, M)
            else:
                matrix(
                    80,
                    310,
                    [["작은 필터", ".04", ".08", ".12"], ["큰 필터", "4", "8", "12"]],
                    140,
                    68,
                    lambda i, j, v: [A, B][i],
                )
            axis(78, 596, 564, cnt)
            x = 78 + 564 * 0.04 / (step * cnt)
            xp = 78 + 564 * round(0.04 / step) / cnt
            dot(x, 596, C, 10)
            t(max(113, x), 517, "0.04", 30, C)
            line(x, 541, x, 588, C, 3)
            cur = x + (xp - x) * (u if k == 1 else 1 if k == 2 else 0)
            dot(cur, 596, A, 11)
            line(cur, 612, cur, 638, A)
            t(max(121, xp), 665, f"정수 {round(0.04 / step)}", 26, A)
            t(360, 764, f"한 칸 = {step:.5f}  ·  양수 구간 확대", 27, M)
        else:
            for j, vals in enumerate(
                [[0.04, 0.08, 0.12], a["tensor"][0], a["channel"][0]]
            ):
                if j == 2 and s == 3:
                    break
                y = 266 + 161 * j
                t(
                    360,
                    y,
                    ["원래 가중치", "공통 눈금으로 복원", "채널별 눈금으로 복원"][j],
                    26,
                    M,
                )
                matrix(
                    72,
                    y + 34,
                    [[f"{v:.4f}" for v in vals]],
                    192,
                    81,
                    lambda r, m, v, j=j: [C, B, A][j],
                )
            if s == 3:
                t(360, 636, "서로 다른 두 값이 같은 칸으로", 29, B)
                steps("실수", "반올림", "복원")
            else:
                steps("복원 오차", "기기 지원", "실제 검증", y=783)
    if n == 38:
        if s < 2:
            for j in range(2):
                x = 205 + 310 * j
                photo(3 + j, x, 368, 239)
                travel(x, 505, x, 568, [A, B][j])
                for z in range(14):
                    h = 25 + 83 * (0.5 + 0.5 * math.sin((z + 3 * j) * 0.64)) ** 3
                    if z == 11 and j:
                        h = 147
                    line(
                        x - 108 + 16 * z,
                        735,
                        x - 108 + 16 * z,
                        735 - h * min(1, f * 2.7),
                        [A, B][j],
                        10,
                    )
            t(360, 797, "입력에 따라 달라지는 활성값  ·  도식", 24, M)
        elif s in [2, 3]:
            side = "maximum" if s == 2 else "clipped"
            top = 8 if s == 2 else 1
            t(360, 263, "네 개의 작은 값과 하나의 큰 값", 27, M)
            axis(92, 363, 536, 8)
            for j in range(9):
                t(92 + 67 * j, 405, j, 25, M)
            for z in [0.1, 0.2, 0.3, 0.4, 7]:
                col = R if z > top else A
                x = 92 + 67 * (z + (min(z, top) - z) * (u if k == 1 else int(k > 1)))
                dot(x, 363, col, 8)
            line(92 + 67 * top, 306, 92 + 67 * top, 388, B, 5)
            t(360, 502, "작은 값만 확대해서 비교", 28, C)
            matrix(
                68,
                548,
                [
                    ["입력", ".10", ".20", ".30", ".40"],
                    ["복원", *[f"{z:.3f}" for z in a[side]["restored"][:4]]],
                ],
                117,
                72,
                lambda i, j, v: [C, A][i],
            )
            t(360, 770, f"평균 절대 오차   {a[side]['typicalMAE']:.5f}", 31, A)
        else:
            t(360, 265, "상한에 따라 달라지는 오차", 32)
            for j, kind in enumerate(["maximum", "clipped"]):
                v = a[kind]
                y = 387 + j * 203
                t(78, y - 36, ["상한 8", "상한 1"][j], 27, [C, B][j], 129, "l")
                line(211, y - 36, 626, y - 36, L, 20)
                line(
                    211,
                    y - 36,
                    211 + 415 * v["restored"][4] / 7 * (u if k == j else 1),
                    y - 36,
                    [C, B][j],
                    20,
                )
                t(
                    360,
                    y + 37,
                    "작은 값 평균 {:.5f}   |   큰 값 {:.4f}".format(
                        v["typicalMAE"], v["tailError"]
                    ),
                    26,
                    I,
                )
            steps(
                *(
                    ["큰 값", "잘림", "정보 손실"]
                    if s == 4
                    else ["범위 비교", "사진 검증", "배포 결정"]
                )
            )
    if n == 39:
        if s < 2:
            for j in range(3):
                y = 305 + 167 * j
                col = [C, B, A][j]
                if not s:
                    photo(3, 154, y, 124)
                    travel(233, y, 318, y, col)
                    chip(
                        492,
                        y,
                        ["실수 모델", "정수로 변환", "학습 중에 모의 실행"][j],
                        col if k >= j else M,
                        310,
                    )
                else:
                    t(
                        156,
                        y,
                        ["원본 보존", "눈금 선택", "실수로 복원"][j],
                        26,
                        col,
                        204,
                    )
                    chip(
                        468,
                        y,
                        ["0.36", "정수 1", "1 × 0.25 = 0.25"][j],
                        col if k >= j else L,
                        317,
                    )
                    if j < 2:
                        travel(468, y + 46, 468, y + 125, col)
            t(360, 785, "학습 중에도 반올림을 반영", 28, A)
        else:
            w = a["before"] + (
                0.1 * (u if k == 2 else 0) if s == 4 else 0.1 if s == 5 else 0
            )
            if s == 3:
                w += 0.011 * math.sin(f * math.pi * 6)
            val = round(w * 4) / 4

            def xx(v):
                return 107 + v * 700

            def yy(v):
                return 664 - 445 * v

            t(360, 244, "계단의 높이 = 반올림한 출력", 25, M)
            for j in range(4):
                x1 = xx(max(0, j * 0.25 - 0.125))
                x2 = xx(min(0.75, j * 0.25 + 0.125))
                y = yy(j * 0.25)
                line(x1, y, x2, y, A, 6)
                t(67, y, f"{j / 4:.2f}", 21, A, 76)
                if j:
                    line(x1, y, x1, y + 111, L, 3)
                t(xx(j / 4), 715, f"{j / 4:.2f}", 23, M)
            line(xx(w), 684, xx(w), yy(val), B, 4)
            dot(xx(w), yy(val), B, 12)
            if s == 4:
                arrow(xx(0.36), 603, xx(0.46), 558, B)
            t(
                360,
                789,
                (f"가중치 {w:.2f}    →    출력 {val:.2f}")
                if s != 4 or k == 2
                else "범위 안에서 기울기를 전달",
                30,
                B,
            )
    if n == 40:
        if s in (0, 1, 5):
            photo(3, 360, 377, 291)
            if s == 0:
                for j, nm in enumerate(["고양이", "개", "자동차"]):
                    chip(157 + 203 * j, 660, nm, [A, B, C][j], 176)
                    travel(360, 537, 157 + 203 * j, 611, [A, B, C][j])
                t(360, 776, "정답표             1            0            0", 26, M)
            else:
                for j in range(2):
                    x = 204 + j * 312
                    travel(360, 531, x, 599, [C, A][j])
                    chip(
                        x,
                        660,
                        ["큰 교사", "작은 학생"][j],
                        M if s == 5 and j == 0 else [C, A][j],
                        240,
                    )
                    t(
                        x,
                        750,
                        (
                            ["점수  4, 2, 0", "배울 점수"]
                            if s == 1
                            else ["훈련에서만", "사진 분류"]
                        )[j],
                        25,
                    )
        elif s in (2, 3):
            b = a["T1"]
            t(360, 285, "고양이       개       자동차", 27, M)
            t(360, 376, "4       2       0" if s == 2 else "1       0.5       0", 42, C)
            v = (
                [r + (z - r) * min(1, f * 2.8) for r, z in zip(b, a["T4"])]
                if s == 3
                else b
            )
            bars(["고양이", "개", "자동차"], v, 497, fmt=".1%", grow=False)
            t(360, 778, "세 확률의 합은 100%", 28, M)
        else:
            chip(190, 308, "정답표", C, 221)
            chip(530, 308, "교사의 분포", B, 221)
            for j in range(2):
                x = 190 + j * 340
                travel(x, 357, x, 431, [C, B][j])
                chip(x, 495, ["정답과 비교", "분포끼리 비교"][j], [C, B][j], 260)
                travel(x, 546, 360, 663, [C, B][j])
            chip(360, 730, "학생 가중치 갱신", A, 316)


def retrieval():
    if n == 41:
        if s < 2 or s == 5:
            for j, (v, c) in enumerate(
                zip(["기준 A", "같은 컵 P", "다른 컵 N"], [A, A, B])
            ):
                x = 157 + 203 * j
                cup(x, 379, c, 0.95 if j != 1 else 0.82, j == 1)
                t(x, 502, v, 26, c, 173)
                if s == 0:
                    rect(x - 90, 260, 180, 275, I if k == j else L, None)
                else:
                    travel(x, 544, x, 614, c)
                    chip(x, 675, ["(1, 0)", "(.8, .6)", "(.6, .8)"][j], c)
            if not s:
                t(360, 676, "손잡이 방향과 색이 달라진다면?", 32, I)
            else:
                steps(
                    *(
                        ["같은 모델", "특징 벡터", "거리 비교"]
                        if s == 1
                        else ["묶음 학습", "사진 검색", "판정 기준"]
                    ),
                    y=783,
                )
        else:
            t(360, 261, "사진을 나타내는 점  ·  두 차원", 25, M)
            x = 173
            y = 640
            z = 315
            grid(x, y - z, 5, 5, z / 5)

            def xy(p, q):
                return x + p * z, y - q * z

            av = xy(1, 0)
            pv = xy(0.8, 0.6)
            v = 0 if s != 4 else (u if k == 0 else 1)
            nv = xy(0.6 * v, 1 - 0.2 * v)
            for point, col in [(nv, B), (pv, A)]:
                line(*av, *point, col, 5)
            for point, col, lab, delta in [
                (av, I, "A", 43),
                (pv, A, "P", 43),
                (nv, B, "N", -43),
            ]:
                dot(*point, col, 14)
                t(point[0] + delta, point[1], lab, 28, col)
            if s == 2:
                steps("세 장 선택", "제곱거리", "같은 컵 0.4")
            else:
                b = a["easy" if s == 3 else "near"]
                t(
                    360,
                    723,
                    "같은 컵 {:.1f}     다른 컵 {:.1f}".format(b["ap"], b["an"]),
                    30,
                )
                t(360, 789, "손실  {:.1f}".format(b["loss"]), 31, B)
    if n == 42:
        if s == 0:
            for j in range(5):
                cup(120 + 119 * j, 340, [C, R, A, B, PURPLE][j], 0.59, j % 2)
            t(360, 477, "사진을 숫자 하나로 표현한 예시", 26, M)
        else:
            for j, (label, vals) in enumerate(
                [("왼쪽 목록", "2     3"), ("오른쪽 목록", "5.1    8    9")]
            ):
                x = 204 + 312 * j
                col = L if j and s == 3 else [C, A][j]
                t(x, 281, label, 28, col)
                chip(x, 366, vals, col, 259, 85, 34)
            if s >= 2:
                t(360, 464, "구역 경계 5", 24, M)
                line(360, 492, 360, 701, M, 2)
        axis(85, 603, 550, 10)
        q = 85 + 4.9 * 55
        t(q - 12, 528, "질의 4.9", 27, B)
        arrow(q, 550, q, 595, B)
        for i, v in enumerate([2, 3, 5.1, 8, 9]):
            col = C if v < 5 else A
            if s == 3 and v > 5:
                col = L
            x = 85 + 55 * v
            dot(x, 603, col, 11)
            t(x, 655, v, 28, col)
            count = 2 if s == 3 else 5
            scanning = k < 2 and i == min(count - 1, int(f * 1.5 * count))
            winner = k == 2 and v == (3 if s == 3 else 5.1)
            if s in (1, 3, 4) and (scanning or winner):
                rect(x - 22, 580, 44, 46, B, None, 22, 4)
        if s in (1, 3, 4):
            b = a["one" if s == 3 else "two"]
            t(360, 767, f"비교 {b['count']}회     선택한 위치  {b['hit']}", 32, I)
        else:
            steps(
                *{
                    0: ["사진 입력", "숫자 변환", "최근접 검색"],
                    2: ["중심 선택", "구역 배정", "목록 저장"],
                    5: ["후보 제한", "회수율", "응답 시간"],
                }[s]
            )
    if n == 43:
        if s < 2:
            for j in range(2):
                x = 206 + 308 * j
                cup(x, 384, [A, A if s else B][j], 1.3, j == 1)
                t(x, 539, ["기준 상품", "비교 상품"][j], 26, M)
                travel(x, 577, 360, 686)
            chip(360, 751, "같은 제품일까?" if not s else "유사도 ≥ 임계값", A, 338)
        else:
            t0 = (
                0.70
                if s <= 3
                else 0.70 + 0.10 * (u if k == 0 else 1)
                if s == 4
                else [0.8, 0.7, 0.8][k]
            )
            xp = lambda v: 85 + (v - 0.4) * 925
            for j, values in enumerate(
                [[0.61, 0.77, 0.84, 0.93], [0.42, 0.68, 0.74, 0.88]]
            ):
                y = 359 + 167 * j
                t(67, y - 74, ["같은 제품", "다른 제품"][j], 27, [A, C][j], 190, "l")
                line(85, y, 640, y, L, 4)
                for val in values:
                    bad = (val < t0) == (j == 0)
                    col = R if bad and s >= 3 else [A, C][j]
                    dot(xp(val), y, col, 11)
                    t(xp(val), y + 39, f"{val:.2f}", 20, col)
            if s >= 3:
                x = xp(t0)
                line(x, 292, x, 552, B, 4)
                t(x, 247, f"{t0:.2f}", 29, B)
                b = {
                    "FP": sum(v >= t0 for v in [0.42, 0.68, 0.74, 0.88]),
                    "FN": sum(v < t0 for v in [0.61, 0.77, 0.84, 0.93]),
                }
                t(
                    360,
                    657,
                    f"오수락 {b['FP']}쌍    ·    오거절 {b['FN']}쌍",
                    34,
                    R,
                )
                t(360, 759, "선 오른쪽은 연결  ·  빨간 점은 오류", 24, M)
            else:
                t(360, 723, "오른쪽일수록 높은 유사도  →", 28, B)


def detect():
    if n == 44:
        if s == 2:
            chip(360, 291, "한 위치의 특징", C, 288)
            for j in range(2):
                x = 202 + 316 * j
                col = [A, B][j]
                travel(360, 343, x, 458, col)
                chip(x, 514, ["분류", "상자와 물체성"][j], col, 279)
                chip(x, 656, ["컵일 확률 0.75", "물체성 0.80"][j], col, 268)
            t(360, 785, "앵커 상자 없이 위치별로 예측", 28, M)
        elif s == 1:
            photo(4, 360, 346, 229)
            for j in range(3):
                x = 80 + j * 203
                travel(360, 480, x + 75, 547)
                size = [12, 6, 3][j]
                grid(x, 568, size, size, 150 / size)
                if j == k:
                    rect(x - 4, 564, 158, 158, B, None, 3, 3)
            t(360, 790, "고해상도                            저해상도", 26, M)
        else:
            x, y = 80, 258
            grid(x, y, 8, 6, 70)

            def box(v, col):
                x1, y1, x2, y2 = v
                rect(
                    x + 8.75 * x1,
                    y + 8.75 * y1,
                    8.75 * (x2 - x1),
                    8.75 * (y2 - y1),
                    col,
                    None,
                    3,
                    5,
                )

            cup(x + 34 * 8.75, y + 20 * 8.75, C, 0.78)
            b = a["base"]
            if s == 4:
                b = a[["base", "lowerClass", "move"][k]]
            if s == 5 and k < 2:
                for j in range(3 if k == 0 else 1):
                    box([[24, 6, 41, 32], [6, 22, 20, 38], [52, 13, 60, 27]][j], R)
            r = list(b["corners"])
            if s == 4 and k == 2:
                r[0] = 26 + 4 * u
                r[2] = 42 + 4 * u
            if s == 3:
                dot(x + 280, y + 210, C)
                travel(x + 280, y + 210, x + 297, y + 175)
                if k == 1:
                    r = [34 - 8 * u, 20 - 12 * u, 34 + 8 * u, 20 + 12 * u]
            if s != 3 or k:
                box(r, A)
            dot(x + 8.75 * (r[0] + r[2]) / 2, y + 175, B, 8)
            if s == 3:
                steps("중심 복원", "크기 복원", "상자 완성")
            elif s == 5:
                steps("정답 배정", "점수 선별", "중복 억제")
            else:
                t(
                    360,
                    764,
                    f"컵   {b['score']:.2f}      중심  ({round((r[0] + r[2]) / 2)}, 20)",
                    32,
                    A,
                )
    if n == 45:
        if s in [0, 1, 5]:
            if s == 1:
                cup(276, 331, A, 0.84)
                cup(448, 331, B, 0.84)
                travel(360, 450, 360, 517, C)
                chip(360, 577, "특징 + 위치  →  인코더", C, 453)
                for j in range(3):
                    x = 154 + j * 206
                    travel(360, 622, x, 704, A)
                    chip(x, 766, f"쿼리 {j + 1}", A)
            else:
                line(87, 560, 634, 560, M, 6)
                for j in range(2):
                    x = 212 + j * 296
                    cup(x, 452, [A, B][j], 1.21)
                    rect(x - 106, 330, 221, 229, [A, B][j], None, 4, 4)
                    t(x, 287, ["왼쪽 컵", "오른쪽 컵"][j], 26, [A, B][j])
                if s == 0:
                    rect(128 + round(15 * u), 349, 225, 224, R, None, 4, 5)
                steps(
                    *(
                        ["예측 3개", "중복 발생", "정답 2개"]
                        if s == 0
                        else ["짝별 학습", "추론", "검출 결과"]
                    ),
                    y=720,
                )
                if s == 5:
                    t(360, 631, "미배정 후보  →  물체 없음", 26, M)
        else:
            for j in range(2):
                cup(360 + 192 * j, 296, [A, B][j], 0.64)
            match = a["best" if s == 4 else "greedy"]
            for j, row in enumerate(a["costs"]):
                y = 432 + 109 * j
                t(153, y, f"후보 {j + 1}", 29, M)
                for m, v in enumerate(row):
                    selected = s >= 3 and match[m] == j and (s == 4 or k == 2 or m == 0)
                    col = [A, B][m] if selected else M
                    chip(360 + 192 * m, y, v, col, 163, 88, 39)
                    if selected:
                        rect(278 + 192 * m, y - 44, 164, 88, col, None, 10, 6)
                        line(
                            292 + 192 * m,
                            y + 32,
                            292 + 192 * m + 133 * (u if k == m else 1),
                            y + 32,
                            col,
                            4,
                        )
                    if s == 2 and j == k and m == int(u > 0.5):
                        rect(278 + 192 * m, y - 44, 164, 88, C, None, 10, 5)
            if s == 2:
                t(360, 770, "분류 비용 + 상자 위치 비용", 29, C)
            else:
                t(
                    360,
                    770,
                    "총비용   " + ("2 + 2 = 4" if s == 4 else "1 + 7 = 8"),
                    36,
                    A if s == 4 else B,
                )
    if n == 46:

        def person(x, y):
            dot(x, y - 55, B, 19)
            line(x, y - 34, x, y + 11, B, 17)
            for j in [-1, 1]:
                line(x, y + 10, x + j * 21, y + 62, B, 11)
                line(x, y - 22, x + 32 * j, y + 8, B, 10)

        if s in [0, 1, 2, 5]:
            rect(50, 273, 620, 346, L)
            for x in range(89, 667, 55):
                line(x, 550, x, 560, M, 2)
            line(50, 555, 670, 555, M, 3)
            x = (
                138 + 233 * f
                if s == 0
                else 367 + 213 * f
                if s == 5
                else 201 + 154 * f
                if s == 1
                else 355
            )
            person(x, 484)
            rect(342, 292, 63, 272, None, "#536674", 2)
            if s == 1:
                arrow(x + 63, 397, x + 175, 397, C)
                rect(x + 75, 416, 97, 139, C, None, 3, 4)
            rect(x - 60, 389, 120, 169, A if x < 305 or x > 457 else B, None, 1, 4)
            t(x, 352, "ID 7", 28, A)
            steps(
                *{
                    0: ["추적 시작", "가림", "다시 찾기"],
                    1: ["이전 위치", "속도 추정", "다음 위치"],
                    2: ["점수 분리", "1차 연결", "남은 트랙"],
                    5: ["다시 관측", "가림 주의", "번호 유지"],
                }[s],
                y=737,
            )
        else:
            t(360, 264, "기존 트랙의 예측 위치와 두 후보", 27, M)
            for j, key in enumerate(["track", "near", "far"]):
                x, y, xx, yy = a[key]
                col = [I, A, R][j]
                rect(
                    64 + 8 * x, 318 + 8 * y, 8 * (xx - x), 8 * (yy - y), col, None, 2, 4
                )
                if j:
                    person(64 + (x + 10) * 8, 318 + (y + 10) * 8)
            t(224, 360, "예측", 25, I)
            for j, key in enumerate(["near", "far"]):
                x = 229 + j * 274
                col = [A, R][j]
                t(x, 613, f"검출 {a[key + 'Score']:.2f}", 25, col)
                if s == 4 or k == 2:
                    t(x, 688, f"겹침 {a[key + 'IoU']:.1%}", 30, col)
                if k == j:
                    rect(x - 110, 584, 220, 138, col, None, 12)
            t(
                360,
                790,
                "기존 번호에 연결할 수 있을까?"
                if s == 3
                else "왼쪽 후보로 7번 위치 갱신",
                29,
                A,
            )
    if n == 47:
        if s == 0:
            cup(254, 429, A, 1.75, True)
            cup(466, 429, B, 1.75)
            line(79, 551, 641, 551, L, 5)
            if k == 1:
                for j in range(2):
                    rect(99 + 259 * j, 299, 262, 263, C, None, 2, 4)
            t(360, 688, "면적은 몇 칸일까?   컵은 몇 개일까?", 28, I)
        else:
            is_id = s >= 3

            def cell(i, j, v):
                v = a["panopticIds"][i][j]
                if not v:
                    return M, D if s != 3 else BG
                if s == 3 and k < 2 and v != k + 1:
                    return L, PANEL
                if s >= 4 and k == 0 and (i - 1) * 3 + j > 6 * u:
                    return M, D
                return (BG, A if not is_id or v == 1 else B)

            arr = [
                [
                    ("컵 " + str(v) if is_id else "컵")
                    if v
                    else ("" if s == 3 else "탁자")
                    for v in row
                ]
                for row in a["panopticIds"]
            ]
            matrix(85, 268, arr, 110, 97, cell, 23)
            if s in (1, 2):
                int(6 * f) if s == 1 else 6
                t(
                    360,
                    743,
                    "의미 지도  ·  픽셀마다 한 종류"
                    if s == 1
                    else "컵  6칸      탁자  14칸",
                    30,
                    A,
                )
                if s == 1:
                    rect(
                        85 + 110 * int(4.99 * f),
                        268 + 97 * (1 if k == 0 else 2),
                        110,
                        97,
                        I,
                        None,
                        6,
                        4,
                    )
                else:
                    for row in [1, 2]:
                        for m in range(3):
                            if (row - 1) * 3 + m < 6 * (u if not k else 1):
                                rect(
                                    195 + m * 110,
                                    268 + 97 * row,
                                    110,
                                    97,
                                    I,
                                    None,
                                    6,
                                    4,
                                )
            else:
                t(
                    360,
                    738,
                    [
                        "마스크 1     |     마스크 2",
                        "하나의 지도에 종류와 번호",
                        "컵 1   3칸     +     컵 2   3칸",
                    ][s - 3],
                    30,
                    A,
                )
    if n == 48:
        if s == 0 or s == 5:
            for j, key in enumerate(["center", "corner", "wide"]):
                x = 67 + 201 * j
                y = 371
                rect(x, y, 181, 181, M, None, 1, 4)
                b = a[key]
                left, top, r, bottom = b["box"]
                rect(
                    x + 18 * left,
                    y + 18 * top,
                    18 * (r - left),
                    18 * (bottom - top),
                    A if k == j else B,
                    D,
                    1,
                    5,
                )
                t(x + 91, 306, ["가운데", "모서리", "납작함"][j], 26)
                t(
                    x + 91,
                    629,
                    format(b["ciou"] if s else b["iou"], ".4f" if s else ".2f"),
                    31,
                    A,
                )
            t(
                360,
                755,
                "겹침 점수  IoU" if not s else "모양까지 반영한 점수  CIoU",
                30,
                C,
            )
        else:
            key = (
                "wide"
                if s == 4
                else "center"
                if (s == 1 and k == 0) or (s == 2 and not k)
                else "corner"
            )
            b = a[key]
            x = 167
            y = 242
            z = 38
            grid(x, y, 10, 10, z)
            rect(x, y, 380, 380, M, None, 2, 4)
            l, top, r, h = b["box"]
            cx = x + (l + r) * z / 2
            cy = y + (top + h) * z / 2
            rect(x + l * z, y + top * z, (r - l) * z, (h - top) * z, A, D, 2, 5)
            if s in (2, 3):
                line(x, y, x + 380, y + 380, C, 3)
                line(cx, cy, cx + (357 - cx) * u, cy + (432 - cy) * u, B, 6)
                dot(357, 432, C)
                dot(cx, cy, B)
            if s == 4:
                line(x, y + 380, x + 380, y, C, 5)
                line(
                    x + l * z,
                    y + h * z,
                    x + (l + u * (r - l)) * z,
                    y + (h + u * (top - h)) * z,
                    B,
                    5,
                )
            t(
                360,
                692,
                [
                    "겹친 넓이 36   /   전체 넓이 100",
                    ("중심 거리² = 2² + 2²" if k else "중심 거리 = 0"),
                    "포위 대각선² = 10² + 10²",
                    "대각선 각도와 비율의 차이",
                ][s - 1],
                27,
                M,
            )
            key = ["iou", "iou", "diou", "ciou"][s - 1]
            t(
                360,
                774,
                ["IoU", "IoU", "DIoU", "CIoU"][s - 1] + f"     {b[key]:.4f}",
                36,
                A,
            )


def geometry():
    if n == 49:
        if s in (0, 4):
            for j in range(2):
                x = 81 + 310 * j
                rect(x, 289, 248, 261, L, D)
                if not s:
                    rect(x + 47, 355, 154, 131, None, B, 5)
                    line(x + 47, 521, x + 201, 521, I, 3)
                    for l in (47, 201):
                        line(x + l, 509, x + l, 531, I, 3)
                    t(x + 124, 604, "80픽셀", 27, B)
                    t(x + 124, 716, "거리  ?", 32, A)
                elif not j:
                    photo(4, x + 124, 418, 244)
                else:
                    for m in range(10):
                        for b in range(10):
                            v = math.dist((m, b), (5, 4))
                            c = (
                                "#90EBDE"
                                if v < 3.5
                                else "#5086BB"
                                if v < 4.3
                                else "#243F5F"
                            )
                            rect(x + 4 + m * 24, 298 + b * 24, 24, 24, None, c, 0)
            if s == 4:
                travel(334, 414, 386, 414, A)
                t(360, 610, "촬영 사진                 깊이 표현 예시", 25, M)
                steps("영상 단서", "거리 학습", "깊이 추정")
        else:
            t(360, 262, "카메라에서 내려다본 투영  ·  도식", 26, M)
            dot(101, 490, I, 15)
            line(110, 490, 642, 490, L, 2)
            objs = [(341, 77, "3 m", "30 cm"), (581, 154, "6 m", "60 cm")]
            if s == 1:
                objs = [
                    (
                        341 + 218 * min(1, 1.5 * f),
                        77 + 65 * max(0, 3 * f - 2),
                        "거리",
                        "폭",
                    )
                ]
            if s in (2, 5):
                objs = objs[:1]
            for j, (x, h, dist, width) in enumerate(objs):
                col = [A, B][j]
                for sign in [-1, 1]:
                    line(101, 490, x, 490 + sign * h, col, 3)
                for sign in [-1, 1]:
                    dot(101 + (x - 101) * u, 490 + sign * h * u, I, 6)
                line(x, 490 - h, x, 490 + h, col, 13)
                t(x, 451 - h, width, 26, col)
                t(x, 528 + h, dist, 27, col)
            line(221, 347, 221, 633, M, 3)
            line(
                221,
                490 - 120 * objs[0][1] / (objs[0][0] - 101),
                221,
                490 + 120 * objs[0][1] / (objs[0][0] - 101),
                C,
                12,
            )
            t(122, 553, "카메라", 22, M)
            t(222, 675, "화면", 23, C)
            if s == 5:
                t(360, 765, "깊이 = 초점거리 × 실제 폭 ÷ 영상 폭", 29, A)
            else:
                t(360, 765, "영상 폭 = 초점거리 × 실제 폭 ÷ 깊이", 29, C)
    if n == 50:
        if s in [0, 1, 2, 3, 4]:
            grid(91, 244, 10, 8, 54)

            def corner(x, y, col, show):
                if show:
                    line(x, y, x + 178, y, col, 12)
                    line(x, y, x, y + 210, col, 12)
                else:
                    line(x, 257, x, 658, col, 12)

            show = s == 4 or s == 1
            x0, y0 = 199, 406
            corner(x0, y0, M, show)
            v = u if s in (0, 1) and k == 0 else 1
            x = x0 + 108 * v
            y = y0 + 54 * v
            corner(x, y, A, show)
            if s == 4 and k > 0:
                travel(x + 46, y0, x + 46, y, B)
            if s == 2:
                for j in range(3):
                    travel(x0, 310 + 118 * j, x, 310 + 118 * j, B)
            elif s == 3:
                for j in range(2):
                    zo = 333 + 150 * j
                    travel(x0, zo, x, zo + 54 * j, [C, B][j])
                    t(475, zo + 18, ["(2, 0)", "(2, 1)"][j], 30, [C, B][j])
            elif s == 4 or s == 1:
                travel(x0, y0, x, y, B)
            elif k:
                travel(x0, y0, x, 406, B)
            t(360, 719, "회색은 이전 위치  ·  민트색은 다음 위치", 24, M)
            t(
                360,
                787,
                [
                    "세로선만 보이는 창",
                    "이동 벡터  (u, v)",
                    "가로 이동 u = 2",
                    "두 방향 모두 가능",
                    "u = 2     v = 1",
                ][s],
                29,
                A,
            )
        else:
            grid(99, 238, 9, 7, 58)
            for j in range(5):
                for m in range(6):
                    x = 123 + m * 84
                    y = 278 + 77 * j
                    if k == 2 and (j == 2 or m == 4):
                        dot(x, y, L, 6)
                    else:
                        arrow(x, y, x + 48, y + 24, C, 4)
                        dot(x + 48 * u, y + 24 * u, A, 5)
            steps("이웃 관찰", "광류 추정", "가림 확인")
    if n == 51:
        if s < 2 or s == 5:
            rect(566, 265, 67, 350, None, C, 6)
            rect(357, 335, 76, 209, None, R, 8)
            for j in [0, 1, 2]:
                y = 298 + 154 * j
                col = A if k == j else M
                rect(81, y - 30, 66, 60, col, PANEL, 7, 4)
                d.polygon(
                    [(148, y - 15), (171, y - 30), (171, y + 30), (148, y + 15)],
                    fill=col,
                )
                if k == j or s != 1:
                    y2 = 430 + j * 12
                    line(171, y, 565, y2, col, 3)
                    if k == j:
                        dot(171 + 394 * u, y + (y2 - y) * u, I, 9)
                    if s == 1:
                        for z in [0.16, 0.32, 0.5, 0.61, 0.8, 0.97]:
                            dot(171 + 394 * z, y + (y2 - y) * z, B, 8)
            t(395, 291, "빨간 물체", 23, R)
            t(594, 656, "배경", 24, C)
            steps(
                *{
                    0: ["사진 여러 장", "장면 학습", "새 시점"],
                    1: ["광선", "공간 좌표", "색과 밀도"],
                    5: ["오차 비교", "새 사진", "관측 한계"],
                }[s]
            )
        else:
            incorrect = s == 3 and k == 1
            num = 1 if s == 2 else 2
            vals = (
                [0.5, 0.25, 0.25]
                if incorrect
                else [
                    *a["one" if num == 1 else "two"]["redWeights"],
                    a["one" if num == 1 else "two"]["finalRGB"][2],
                ]
            )
            t(
                360,
                265,
                "길이 보정을 빠뜨린 경우" if incorrect else "광선이 지나는 구간",
                28,
                B if incorrect else M,
            )
            for j in range(num):
                rect(
                    219 + j * 188 / num,
                    344,
                    188 / num - 4,
                    138,
                    None,
                    R if not j else "#DE6C60",
                    4,
                )
            rect(540, 344, 67, 138, None, C, 5)
            travel(92, 413, 636, 413, I)
            t(312, 525, "앞 물체", 24, R)
            t(573, 525, "뒤 배경", 24, C)
            x = 73
            for j, v in enumerate(vals):
                z = v * 573
                col = C if j == len(vals) - 1 else [R, "#DF7465"][j]
                rect(x, 588, z - 2, 84, None, col, 4)
                t(x + z / 2, 629, format(v, ".1%"), 28, BG, z - 5)
                x += z
            t(275, 765, "합성한 색", 29, M)
            rect(
                391,
                726,
                111,
                79,
                None,
                (round(sum(vals[:-1]) * 255), 0, round(vals[-1] * 255)),
                6,
            )


def learning():
    if n == 52:
        if s == 0:
            photo(3, 360, 348, 223)
            for j in range(5):
                x = 112 + 124 * j
                rect(x - 40, 555, 80, 115, A if j < 5 * f else L)
                if j < 4:
                    travel(x + 41, 612, x + 82, 612)
            if k == 2:
                line(112, 555, 112, 503, B)
                line(112, 503, 608, 503, B)
                arrow(608, 503, 608, 553, B)
            steps("사진 입력", "층 쌓기", "지름길")
        elif s in [1, 2, 4]:
            backward = s == 4
            chip(360, 276, "손실 기울기  1.0" if backward else "입력   1.0", I, 253)
            for j in range(2):
                x = 200 + j * 320
                c = [A, B][j]
                travel(360, 328, x, 409, c)
                chip(x, 477, ["그대로  1.0", "변환  0.2"][j], c, 255, 92)
                travel(x, 541, 360, 650, c)
            dot(360, 673, I, 26)
            t(360, 669, "+", 31, BG)
            t(
                360,
                755,
                "입력 쪽 기울기   1.2" if backward else "더한 출력   1.2",
                33,
                A,
            )
        else:
            t(360, 267, "출력에서 입력 쪽으로", 28, M)
            for j, kind in enumerate(["branch", "residual"]):
                b = a[kind]
                y = 399 + j * 212
                col = [B, A][j]
                t(360, y - 61, ["변환 경로만", "지름길 포함"][j], 26, col)
                for m, v in enumerate([1, b["oneBlock"], b["twoBlocks"]]):
                    x = 588 - 228 * m
                    chip(x, y + 19, f"{v:.2f}", col if k + 1 >= m else M, 131, 73, 31)
                    if m < 2:
                        travel(x - 72, y + 19, x - 159, y + 19, col)
            t(360, 758, "블록 2개  ·  양수 입력의 예", 27, M)
    if n == 53:
        if not s:
            chip(360, 307, "고정된 기본 모델", C, 310, 100, 32)
            for j, txt in enumerate(["상품 사진", "풍경 사진", "음식 사진"]):
                x = 153 + 207 * j
                travel(360, 378, x, 499, [A, B, PURPLE][j])
                chip(x, 568, txt, [A, B, PURPLE][j])
            t(360, 726, "작업마다 작은 보정 가중치만 학습", 31, A)
        elif s in (1, 4):
            chip(360, 285, "입력   (3, 1)", A, 304)
            travel(360, 338, 360, 392)
            matrix(
                202,
                409,
                [[1, 0], [0, 1]] if s == 1 else a["mergedMatrix"],
                158,
                93,
                lambda j, m, v: B if k == j else I,
                33,
            )
            travel(360, 610, 360, 679)
            chip(360, 743, "출력   (3, 1)" if s == 1 else "출력   (5, 2)", A, 311)
        elif s == 2:
            for j, vals in enumerate([[3, 1], [2], [4, 2]]):
                y = 281 + j * 208
                t(115, y, ["입력", "압축", "확장"][j], 26, M)
                for l, v in enumerate(vals):
                    x = 409 + (l - (len(vals) - 1) / 2) * 246
                    dot(x, y, [C, A, B][j], 44)
                    t(x, y, v, 34, BG)
                    if j == 0:
                        travel(x, y + 57, 409, y + 152, C)
                    if j == 2:
                        travel(409, y - 152, x, y - 57, B)
            t(360, 803, "A = (1, -1)       B = (2, 1) 전치", 25, M)
        else:
            for j in range(2):
                x = 201 + 318 * j
                col = [C, B][j]
                chip(
                    x,
                    318,
                    (
                        ["원래 가중치", "보정 경로"]
                        if s == 3
                        else ["두 경로", "병합한 경로"]
                    )[j],
                    col,
                    260,
                )
                travel(x, 374, x, 475, col)
                chip(
                    x,
                    539,
                    (["(3, 1)", "(2, 1)"] if s == 3 else ["(5, 2)", "(5, 2)"])[j],
                    col,
                    225,
                    87,
                    37,
                )
                travel(x, 598, 360, 678, col)
            chip(360, 746, "합계   (5, 2)" if s == 3 else "같은 출력", A, 320, 86, 33)
    if n == 54:
        if s in (0, 5):
            photo(3, 360, 408, 352)
            if not s:
                x, y, z = 250, 326, 99
                rect(x, y, z, z, B, None, 3, 4)
                line(x, y + z, 256, 636, B, 2)
                line(x + z, y + z, 464, 636, B, 2)
                photo(6, 360, 722, 188)
            else:
                steps("특징 추출", "사진 비교", "활용", y=719)
        elif s == 4:
            for j, (st, val, col) in enumerate(
                [
                    ("이전 교사", 0.6, C),
                    ("새 학생", 0.8, B),
                    ("갱신한 교사", a["teacherUpdate"], A),
                ]
            ):
                if j == 2 and k == 0:
                    continue
                y = 331 + 143 * j
                t(162, y, st, 26, col)
                line(290, y, 542, y, L, 19)
                line(
                    290,
                    y,
                    290 + 252 * (val if j < 2 or k == 2 else 0.6 + 0.02 * u),
                    y,
                    col,
                    19,
                )
                t(609, y, f"{val:.2f}", 32, col)
            t(360, 748, "0.9 × 0.60 + 0.1 × 0.80 = 0.62", 30, A)
        else:
            t(103, 263, "교사", 27, C)
            t(103, 579, "학생", 27, B)
            for j, name in enumerate(["G1", "G2", "L1", "L2"]):
                x = 136 + j * 149
                photo([3, 5, 6, 7][j], x, 692, 122)
                t(x, 791, name, 24, B)
                if j < 2:
                    photo([3, 5][j], 288 + j * 150, 338, 128)
                    t(288 + j * 150, 240, name, 24, C)
            if s == 1:
                t(360, 489, "넓게 본 G   ·   작게 본 L", 27, M)
            else:
                keys = ["G1", "G2", "L1", "L2"]
                pairs = a["globalOnly"] if s == 2 and k < 2 else a["withLocals"]
                for j, (teacher, student) in enumerate(pairs):
                    x = 288 + keys.index(teacher) * 150
                    xx = 136 + keys.index(student) * 149
                    active = (s == 2 and (k == 2 or j == k)) or (
                        s == 3 and student == "L1"
                    )
                    if active:
                        travel(x, 414, xx, 613, A)
                    else:
                        arrow(x, 414, xx, 613, L, 3)
    if n == 55:
        if s in (1, 5):
            for j, (nm, values) in enumerate(
                [
                    ("입력 신호", [1, 1]),
                    ("특징 계수", [0, 0, "√2"]),
                    ("복원한 값", [1, 1]),
                ]
            ):
                y = 281 + j * 210
                t(132, y, nm, 26, M)
                for m, v in enumerate(values):
                    x = 460 + (m - (len(values) - 1) / 2) * 151
                    if j:
                        for delta in [-0.5, 0.5] if j == 1 else [-1, 0, 1]:
                            travel(
                                460 + delta * 151,
                                y - 154,
                                x,
                                y - 55,
                                A
                                if (j == 1 and m == 2) or (j == 2 and delta == 1)
                                else L,
                            )
                    chip(x, y, v, B if j == 1 else C, 105, 82, 32)
        elif s in (0, 2):
            grid(167, 271, 5, 5, 77)
            x = 167
            y = 656
            z = 308
            for m in range(2):
                arrow(x, y, x + 415 * (1 - m), y - 415 * m, M)
            t(545, 305, "(1, 1)", 26, I)
            dot(x + z, y - z, I, 14)
            if s == 0:
                travel(x, y, x + z, y - z, B)
            else:
                arrow(x, y, x + z, y, C)
                arrow(x + z, y, x + z, y - z, C)
                if not k:
                    dot(x + min(1, 2 * u) * z, y - max(0, 2 * u - 1) * z, I)
                else:
                    travel(x, y, x + z, y - z, B)
            t(
                360,
                766,
                "관측한 활성 벡터" if not s else "두 축의 합   =   대각선 한 방향",
                29,
                M,
            )
        else:
            key = "largePenalty" if s == 4 and k >= 1 else ""
            h = a[key + "Short" if key else "short"]
            b = a[key + "Exact" if key else "diagonal"]
            t(360, 257, "벌점 계수   {:.1f}".format(b["penalty"]), 31, M)
            for j, case in enumerate([h if s == 4 else a["axes"], b]):
                y = 359 + 175 * j
                t(
                    360,
                    y,
                    ["짧은 대각선" if s == 4 else "가로와 세로", "정확한 대각선"][j],
                    27,
                    I,
                )
                x = 85
                z = 300 if key else 1320
                xx = x + case["squaredError"] * z
                line(x, y + 68, xx, y + 68, R, 23)
                line(
                    xx,
                    y + 68,
                    xx + case["l1"] * case["penalty"] * z * (u if j == k else 1),
                    y + 68,
                    A,
                    23,
                )
                t(595, y + 68, "{:.3f}".format(case["loss"]), 29, I)
            t(252, 757, "복원 오차", 26, R)
            t(455, 757, "희소성 벌점", 26, A)


def mix_audio(n):
    # Resample before resetting timestamps so the last loudnorm block stays contiguous.
    item = get(n)
    work = item["work"]
    duration = read(work / "timeline.json")[-1]["until"]
    from imageio_ffmpeg import get_ffmpeg_exe

    subprocess.run(
        [
            get_ffmpeg_exe(),
            "-y",
            "-loglevel",
            "error",
            "-i",
            work / "silent.mp4",
            "-i",
            work / "voice.wav",
            "-c:v",
            "copy",
            "-af",
            PROFILE["audioFilter"] + ",aresample=48000,asetpts=N/SR/TB",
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
            work / "overview.mp4",
        ],
        check=True,
    )
    shutil.copyfile(work / "overview.mp4", item["out"] / "overview.mp4")
