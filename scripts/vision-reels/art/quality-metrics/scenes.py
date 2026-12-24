"""The camera image, probe windows, errors and scores come from the same experiment."""

from graphics import *
from math import pi, sin
import cv2

cv2.setNumThreads(1)
CUES = json.loads((WORK / "timeline.json").read_text(encoding="utf8"))
FPS = 24
DURATION = CUES[-1]["until"]
LABEL = [
    "화질 평가 지표",
    "실험 설계",
    "픽셀 오차",
    "국소 구조",
    "SSIM 지도",
    "학습된 거리",
    "정렬 오차",
    "지표 선택",
]


def label(im, x, y, text, color=INK, size=37):
    txt(im, x, y, text, size, color)


def linepair(im, y, left, right, c=INK):
    txt(im, 60, y, left, 39, SILVER, "r")
    txt(im, 1020, y, right, 43, c, "b", "r", 610)


def note(im, s):
    txt(im, 540, 1422, s, 34, SILVER, "r", "c", 990)


def reveal(im, src, dst, x, y, p):
    im.paste(src, (x, y))
    t = round(p * src.width)
    if t:
        im.paste(dst.crop((0, 0, t, dst.height)), (x, y))
    if 0 < t < src.width:
        box(im, x + t - 2, y, 4, src.height, INK)


def zoom(im, key, rect, x, y, w, h, nearest=False):
    a, b, c, d = rect
    im.paste(
        data(key).resize(
            (w, h),
            Image.Resampling.NEAREST if nearest else Image.Resampling.BICUBIC,
            box=(a, b, c, d),
        ),
        (x, y),
    )


def heads(im, q):
    s = q["scene"]
    txt(im, 58, 90, "AI CONCEPTS", 33, INK, "e")
    txt(im, 331, 90, "/   " + LABEL[s], 32, A)
    txt(im, 1020, 90, f"{s + 1:02}   /   08", 32, SILVER, "m", "r")
    box(im, 60, 143, 960, 2, LINE)
    txt(im, 55, 249, q["title"], 73, INK, "h", "l", 970)


def image_pair(im, progress=1, metric="", region=None, keys=KEY):
    for j, key in enumerate(keys):
        y = 386 + 501 * j
        col = COL[j]
        txt(im, 60, y, "A   밝기 이동" if not j else "B   무작위 잡음", 42, col)
        h = 399
        rect = region or (20, 0, 452, 180)
        if metric:
            val = R[key][metric]
            tag = {
                "psnr": f"PSNR   {val:.2f} dB",
                "ssim": f"SSIM   {val:.3f}",
                "lpips": f"LPIPS   {val:.3f}",
            }[metric]
            txt(im, 1020, y, tag, 44, INK, "m", "r")
        part = picture(key, 960, h, rect)
        reveal(im, picture("reference", 960, h, rect), part, 60, y + 48, progress)
        box(im, 60, y + 48, 6, h, col)


@cache
def opening_frames():
    if not (WORK / "lens.mp4").exists():
        return []
    movie = cv2.VideoCapture(str(WORK / "lens.mp4"))
    images = []
    while True:
        ok, frame = movie.read()
        if not ok:
            break
        images.append(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
    movie.release()
    return images


def intro(im, k, p, t):
    if k == 0:
        frames = opening_frames()
        f = frames[min(len(frames) - 1, round(t * 24))] if frames else raw("studio")
        im.paste(f.resize((1080, 720), Image.Resampling.LANCZOS), (0, 385))
        txt(im, 60, 1186, "같은 원본", 46, A)
        txt(im, 1020, 1186, "두 가지 변화", 46, B, "b", "r")
        txt(im, 60, 1292, "PSNR    /    SSIM    /    LPIPS", 49, INK, "m")
        note(im, "도입 영상  ·  3D 경로 추적 렌더링")
    else:
        image_pair(
            im,
            ease(p * 1.45) if k == 1 else 1,
            "psnr" if k == 3 else "",
            (150, 0, 390, 100),
        )
        if k == 1:
            for y in [434, 935]:
                edge(im, 306, y + 14, 291, 116, GOLD, 5)
        if k == 2:
            y = 434 if p < 0.45 else 935
            edge(im, 60, y, 960, 399, COL[int(p >= 0.45)], 5)
        note(
            im,
            [
                "",
                "같은 위치를 4배 확대",
                "밝기 +10   /   픽셀별 ±10",
                "회색조 8비트   ·   직접 계산",
            ][k],
        )


def setup(im, k, p, t):
    keys = ["reference", "A10", "B10", "reference"]
    key = keys[k]
    src = picture("studio" if k == 0 else "reference", 960, 640)
    reveal(im, src, picture(key, 960, 640), 60, 388, ease(p * 1.55))
    if k == 3:
        linepair(im, 1110, "밝기 범위", "0  –  255")
        box(im, 62, 1195, 956, 42, LINE)
        lo, hi = np.asarray(raw("reference")).min(), np.asarray(raw("reference")).max()
        lo, hi = int(lo), int(hi)
        x = lambda l: 62 + int(956 * l / 255)
        box(im, x(lo), 1195, x(hi) - x(lo), 42, A)
        for u in [lo, hi]:
            txt(im, x(u), 1297, u, 43, INK, "m", "c")
            dot(im, x(u + 10 * sin(2 * pi * p)), 1216, 12, GOLD)
        note(im, "청록   원본의 범위      노랑   ±10 변화 예시")
    elif k == 0:
        linepair(im, 1132, "기준 영상", "480 × 320 px", A)
        linepair(im, 1254, "가상 카메라", "본체 너비 128 mm")
        note(im, "Mitsuba 3   /   자체 설계한 3D 모형 1개")
    else:
        linepair(
            im,
            1112,
            "A   밝기 이동" if k == 1 else "B   무작위 잡음",
            "모두 +10" if k == 1 else "무작위 ±10",
            COL[k - 1],
        )
        a = field(key, "diff")[20, 113:121]
        for i, v in enumerate(a):
            x = 60 + i * 121
            level = ease((p * 1.5 - i * 0.1) * 2)
            c = A if v > 0 else B
            box(im, x, 1190, 111, 119, CARD, 12)
            if level > 0:
                box(im, x, 1309 - 7 * level, 111, 7 * level, c)
                txt(im, x + 56, 1249, f"{v:+d}", 43, c, "m", "c")
        note(im, "표본 픽셀 8개   /   비교본의 밝기 − 원본의 밝기")


def mse(im, k, p, t):
    if k <= 2:
        ref = np.array(raw("reference"))[90, 100, 0].item()
        txt(im, 60, 392, "같은 좌표의 밝기", 42)
        txt(im, 1020, 392, "x 100    y 90", 39, SILVER, "m", "r")
        im.paste(picture("reference", 960, 316, (40, 70, 200, 123), True), (60, 457))
        edge(im, 417, 574, 13, 13, GOLD, 3)
        ln(im, [(423, 580), (565, 695), (784, 695)], GOLD, 3)
        txt(im, 808, 695, f"{ref}", 51, GOLD, "m")
        for j, key in enumerate(KEY):
            y = 900 + j * 212
            v = int(field(key, "diff")[90, 100])
            txt(im, 60, y, "AB"[j], 57, COL[j], "e")
            txt(im, 152, y, f"{ref + v} − {ref}", 54, INK, "m")
            if k > 1 or (k and p >= j * 0.45):
                txt(im, 490, y, f"= {v:+d}", 57, COL[j], "m")
            if k == 2 and p >= j * 0.33:
                txt(im, 1007, y, "→  100", 61, GOLD, "b", "r")
                box(im, 489, y + 61, round(475 * ease(p * 2)), 5, GOLD)
        if not k:
            box(im, 155, 989, round(365 * ease(p * 1.8)), 5, GOLD)
        txt(
            im,
            540,
            1297,
            ["비교본  −  원본", "크기는 같고 방향은 반대", "(+10)²  =  (−10)²  =  100"][
                k
            ],
            51,
            INK,
            "b",
            "c",
        )
        note(im, "왼쪽 위가 좌표 (0, 0)   ·   픽셀 확대")
    elif k in [3, 6]:
        txt(im, 60, 386, "A   밝기 이동", 41, A)
        txt(im, 567, 386, "B   무작위 잡음", 41, B)
        for j, key in enumerate(KEY):
            x = 60 + j * 500
            dif = field(key, "diff")[14:19, 113:118]
            for row in range(5):
                for col in range(5):
                    v = dif[row, col]
                    after = p * 1.7 > (row + col) * 0.12 + 0.23
                    c = GOLD if after else (A if v > 0 else B)
                    xx = x + col * 92
                    yy = 451 + row * 92
                    box(im, xx, yy, 87, 87, c, 6)
                    txt(
                        im,
                        xx + 43,
                        yy + 43,
                        "100" if after else f"{v:+d}",
                        34,
                        BG,
                        "m",
                        "c",
                    )
        txt(im, 540, 1024, "153,600개 픽셀의 평균", 45, SILVER, "b", "c")
        txt(im, 540, 1187, "MSE = 100", 106, INK, "e", "c")
        note(im, "5 × 5 영역 발췌    /    차이 → 제곱오차")
    else:
        txt(im, 60, 409, "최대 신호값 255   /   8비트", 42, SILVER)
        txt(im, 540, 567, "10 × log (255² / MSE)", 68, INK, "b", "c", 972)
        txt(im, 1015, 412, "상용로그  ·  밑 10", 36, A, "b", "r")
        for j, key in enumerate(KEY):
            y = 745 + j * 307
            im.paste(picture(key, 342, 228), (60, y))
            txt(im, 457, y + 52, "AB"[j] + "    MSE  100", 43, COL[j], "m")
            txt(im, 452, y + 151, f"{R[key]['psnr']:.2f} dB", 82, INK, "e")
            box(im, 457, y + 223, round(527 * ease(p * 1.75)), 4, COL[j])
        note(im, "오차가 작을수록 PSNR은 높아진다")


def window(im, k, p, t):
    if k <= 2:
        x = round([130, 231, 219][k] + [100, -12, 0][k] * ease(p))
        y = round([20, 20, 161][k] + [0, 141, 0][k] * ease(p))
        im.paste(picture("reference", 960, 640), (60, 360))
        xx, yy = 60 + 2 * x + 1, 360 + 2 * y + 1
        edge(im, xx - 11, yy - 11, 23, 23, GOLD, 3)
        ln(im, [(xx - 11, yy + 11), (210, 1029)], GOLD, 2)
        rect = (x - 5, y - 5, x + 6, y + 6)
        for j, key in enumerate(["reference", "B10"]):
            px = 60 + 311 * j
            zoom(im, key, rect, px, 1030, 270, 270, True)
            edge(im, px, 1030, 270, 270, [GOLD, B][j], 4)
            txt(im, px + 135, 1340, ["원본", "B   잡음"][j], 32, INK, "b", "c")
        txt(im, 704, 1084, "11 × 11 px", 45, A, "e")
        txt(im, 704, 1181, "국소 SSIM", 39, SILVER)
        txt(im, 701, 1271, f"{local('B10', x, y):.3f}", 70, INK, "m")
        note(
            im,
            "밝기 유사도   ×   대비 유사도   ×   구조 유사도"
            if k == 2
            else "가우스 가중치   ·   중심에 높은 비중",
        )
    else:
        key = KEY[k - 3]
        txt(im, 60, 385, "배경의 연속된 픽셀 24개", 43)
        for j, z in enumerate(["reference", key]):
            x = 60 + 500 * j
            im.paste(picture(z, 460, 270, (185, 8, 231, 35), True), (x, 449))
            txt(
                im,
                x + 230,
                765,
                ["원본", "A   밝기 이동" if k == 3 else "B   잡음"][j],
                37,
                [SILVER, COL[k - 3]][j],
                "b",
                "c",
            )
        pix = np.array(raw("reference"))[20, 190:214, 0]
        base = int(np.mean(pix) // 10 * 10)
        txt(im, 62, 858, "밝기", 33, SILVER)
        for level in range(base - 10, base + 21, 10):
            yy = 1167 - (level - base) * 12
            txt(im, 147, yy, level, 33, SILVER, "m", "r")
            ln(im, [(170, yy), (1010, yy)], LINE, 2)
        for j, z in enumerate(["reference", key]):
            vals = np.asarray(raw(z))[20, 190:214, 0]
            points = [
                (176 + i * 36, 1167 - 12 * (int(v) - base)) for i, v in enumerate(vals)
            ]
            show = len(points) if not j else 1 + round(23 * ease(p * 1.5))
            c = COL[k - 3] if j else SILVER
            if show > 1:
                ln(im, points[:show], c, 5)
            for pt in points[:show]:
                dot(im, *pt, 6, c)
        txt(im, 1014, 1354, "픽셀 위치  →", 31, SILVER, "r", "r")
        note(im, "같은 행의 밝기   /   y = 20,  x = 190~213")


def maps(im, k, p, t):
    if k < 4:
        x, y = (219, 161) if k == 2 else (99, 20)
        im.paste(picture("B10", 940, 620, (5, 5, 475, 315)), (70, 394))
        reveal(
            im,
            picture("B10", 940, 620, (5, 5, 475, 315)),
            picture("ssimB10", 940, 620),
            70,
            394,
            ease(p * 1.2) if k == 0 else 1,
        )
        if k >= 2:
            xx = 70 + (x - 5) * 2 + 1
            yy = 394 + (y - 5) * 2 + 1
            for rad in [13, 23 + round(10 * (1 - p))]:
                ImageDraw.Draw(im).ellipse(
                    (xx - rad, yy - rad, xx + rad, yy + rad), outline=INK, width=4
                )
            ln(im, [(xx, yy + 23), (xx, 1058), (772, 1058)], INK, 3)
            txt(im, 60, 1141, "렌즈 경계" if k == 2 else "매끈한 배경", 48)
            txt(im, 1020, 1141, f"SSIM  {local('B10', x, y):.3f}", 56, GOLD, "m", "r")
        else:
            linepair(im, 1123, "B   무작위 잡음", "국소 SSIM", B)
        ramp(im, 70, 1248, 940, 28)
        for val, col in [(0, B), (0.5, SILVER), (1, A)]:
            txt(im, 95 + val * 890, 1326, f"{val:.1f}", 36, col, "m", "c")
        note(im, "테두리 5 px 제외   /   창 중심 470 × 310곳")
    elif k == 4:
        for j, key in enumerate(KEY):
            x = 60 + 496 * j
            txt(im, x, 426, ["A   밝기 이동", "B   잡음"][j], 42, COL[j])
            im.paste(picture(key, 464, 309), (x, 492))
            im.paste(picture("ssim" + key, 464, 306), (x, 815))
            txt(im, x + 232, 1245, f"{R[key]['ssim']:.3f}", 88, INK, "e", "c")
            box(im, x, 1343, round(464 * ease(p * 1.8) * R[key]["ssim"]), 7, COL[j])
        note(im, "평균 SSIM    /    같은 색 범위 0~1")
    else:
        txt(im, 60, 395, "평균 SSIM", 44)
        for i, col in enumerate(COL):
            txt(im, 674 + i * 202, 395, ["A  밝기", "B  잡음"][i], 38, col)
        for v in [0, 0.25, 0.5, 0.75, 1]:
            yy = 1200 - 640 * v
            txt(im, 161, yy, f"{v:.2f}", 34, SILVER, "m", "r")
            ln(im, [(182, yy), (1020, yy)], LINE, 2)
        for j, dx in enumerate([5, 10, 20]):
            x = 283 + j * 315
            txt(im, x, 1274, dx, 45, INK, "m", "c")
            for n, c in enumerate(COL):
                score = R["AB"[n] + str(dx)]["ssim"]
                y = round(1200 - 640 * score)
                if j:
                    ln(
                        im,
                        [
                            (
                                x - 315,
                                round(
                                    1200
                                    - 640 * R["AB"[n] + str([5, 10][j - 1])]["ssim"]
                                ),
                            ),
                            (x, y),
                        ],
                        c,
                        5,
                    )
                dot(im, x, y, 13, c)
                if p * 3.9 > j:
                    txt(
                        im,
                        x,
                        y - 53 if not n else y + 53,
                        f"{score:.3f}",
                        38,
                        c,
                        "m",
                        "c",
                    )
        txt(im, 1015, 1342, "변화량  |Δ|", 36, SILVER, "b", "r")
        note(im, "원본 1장   /   같은 잡음 부호, 크기만 변경")


def learned(im, k, p, t):
    if k in [0, 5, 6]:
        image_pair(im, 1, "lpips" if k else "", (64, 34, 400, 174))
        note(
            im,
            [
                "원본에 더 가까워 보이는 쪽은?",
                "LPIPS  v0.1   /   낮을수록 유사",
                "SqueezeNet 예측   ·   관찰자 평점과 구별",
            ][0 if k == 0 else k - 4],
        )
    elif k == 3:
        txt(im, 60, 389, "학습 과정의 예", 40, A)
        im.paste(picture("reference", 588, 392), (246, 457))
        txt(im, 540, 900, "기준", 37, SILVER, "r", "c")
        for j, key in enumerate(KEY):
            x = 60 + 495 * j
            im.paste(picture(key, 465, 310), (x, 969))
            edge(im, x, 969, 465, 310, COL[j], 3)
            txt(im, x + 232, 1336, ["후보 A", "후보 B"][j], 38, COL[j], "b", "c")
        note(im, "어느 쪽이 기준에 더 가까운가?   ·   모식도")
    elif k == 1:
        for j, key in enumerate(["reference", "B10"]):
            x = 60 + j * 500
            im.paste(picture(key, 460, 307), (x, 389))
            txt(
                im,
                x + 230,
                754,
                ["기준 영상", "B   잡음"][j],
                40,
                [INK, B][j],
                "b",
                "c",
            )
            ln(im, [(x + 230, 809), (x + 230, 919)], LINE, 5)
            dot(im, x + 230, 811 + 100 * ease(p * 2), 10, A)
        box(im, 59, 923, 962, 147, CARD, 18)
        txt(im, 540, 998, "SqueezeNet   /   같은 가중치", 49, INK, "b", "c")
        for j in range(7):
            x = 80 + j * 137
            box(im, x, 1161, 97, 95, A if p * 14 >= j + 6 else LINE, 8)
            txt(im, x + 48, 1208, j + 1, 42, BG, "m", "c")
        txt(im, 540, 1334, "7개 층의 출력", 42, A, "b", "c")
        note(im, "추론 과정 모식도   ·   회색조를 RGB에 복제")
    else:
        txt(im, 60, 390, "층별 거리 기여량", 46)
        txt(im, 822, 392, "A  밝기", 36, A, "b", "r")
        txt(im, 1020, 392, "B  잡음", 36, B, "b", "r")
        for i in range(7):
            yy = 506 + i * 102
            txt(im, 60, yy, f"L{i + 1}", 38, SILVER, "m")
            for j, key in enumerate(KEY):
                v = R[key]["layers"][i]
                box(im, 172, yy - 27 + j * 32, 806, 22, CARD, 3)
                wd = (
                    round(806 * v / 0.14 * ease((p * 1.6 - i * 0.1) * 2))
                    if k == 2
                    else round(806 * v / 0.14)
                )
                box(im, 172, yy - 27 + j * 32, wd, 22, COL[j], 3)
                if j == 1 and i == 3:
                    txt(im, 1010, yy - 26, f"{v:.3f}", 31, INK, "m", "r")
        for c in [0, 0.07, 0.14]:
            txt(im, 175 + round(c / 0.14 * 798), 1215, f"{c:.2f}", 33, SILVER, "m", "c")
        for j, key in enumerate(KEY):
            txt(
                im,
                63 + 495 * j,
                1329,
                "AB"[j] + f"   {R[key]['lpips']:.3f}",
                54,
                COL[j],
                "m",
            )
        note(im, "정규화한 특징의 차이 → 제곱 → 가중합 → 공간 평균")


def shifted(im, k, p, t):
    if k in [0, 3]:
        txt(im, 60, 394, "렌즈 눈금 확대", 44)
        txt(
            im,
            1017,
            394,
            "이동  +1 px" if k == 0 else "정렬  −1 px",
            42,
            GOLD,
            "b",
            "r",
        )
        for j in range(2):
            y = 455 + j * 409
            im.paste(picture("reference", 960, 320, (208, 97, 268, 117), True), (60, y))
            if j:
                # The crop leaves the edge untouched. Actual correspondences are offset by one pixel.
                shift = ease(p * 1.8) if k == 0 else 1 - ease(p * 1.65)
                buf = picture("shift", 992, 320, (208, 97, 270, 117), True)
                left = round((1 - shift) * 16)
                im.paste(buf.crop((left, 0, left + 960, 320)), (60, y))
            for xx in (371, 705):
                box(im, xx, y, 3, 320, GOLD)
            txt(im, 60, y + 359, ["원본", "비교본"][j], 36, [SILVER, A][j])
        linepair(
            im,
            1329,
            "가로 평가 범위",
            "480열" if k == 0 else "겹친 479열   ·   MSE 0",
            A,
        )
        note(
            im,
            "이동본 첫 열은 원본 첫 열로 채움"
            if k == 0
            else "원본의 왼쪽 479열과 이동본의 오른쪽 479열 비교",
        )
    elif k == 1:
        reveal(
            im,
            picture("shift", 960, 640),
            picture("error", 960, 640),
            60,
            396,
            ease(p * 1.5),
        )
        linepair(im, 1148, "차이 영상", "절댓값 × 5", GOLD)
        linepair(im, 1284, "검정", "같은 밝기")
        note(im, "표시할 때만 5배 증폭   /   255에서 포화")
    elif k == 2:
        for j, key in enumerate(["B10", "shift"]):
            y = 415 + j * 473
            txt(im, 61, y, ["B   잡음", "C   한 칸 이동"][j], 43, [B, GOLD][j])
            txt(im, 1020, y, f"{R[key]['psnr']:.2f} dB", 53, INK, "e", "r")
            im.paste(picture(key, 960, 361, (84, 51, 424, 179)), (60, y + 55))
        note(im, "PSNR    /    480 × 320 전체를 평가")
    else:
        reveal(
            im,
            picture("shift", 960, 640),
            picture("reference", 960, 640),
            60,
            389,
            ease(p * 1.5),
        )
        edge(im, 62, 391, 956, 636, A, 6)
        box(im, 1016, 390, 4, 636, B)
        linepair(im, 1141, "확인  01", "같은 위치에 맞추기", A)
        linepair(im, 1278, "확인  02", "겹치는 영역만 평가", A)
        note(im, "청록   공통 영역     주황   제외할 열 (강조 표시)")


def finish(im, k, p, t):
    if k == 0:
        image_pair(im, ease(p * 2.1), "psnr", (150, 0, 390, 100))
        note(im, "같은 오차 크기   /   서로 다른 무늬")
    elif k < 4:
        key = "ssimB10" if k == 1 and p > 0.43 else "B10" if k != 3 else "reference"
        im.paste(picture(key, 960, 490, (0, 23, 470, 263)), (60, 376))
        for j, (a, b) in enumerate(
            [
                ("PSNR  ↑", "픽셀 복원 오차"),
                ("SSIM  ↑", "국소 구조 유사도"),
                ("LPIPS  ↓", "신경망 특징 거리"),
            ]
        ):
            y = 978 + j * 153
            active = j == (0 if k == 1 and p < 0.43 else 1 if k == 1 else 2) or k == 3
            col = A if active else SILVER
            txt(im, 60, y, a, 53, col)
            txt(im, 1020, y, b, 45, INK if active else SILVER, "b", "r")
            box(im, 60, y + 69, 960, 2, col if active else LINE)
        note(im, "모두 원본과 비교하는 완전 참조 지표")
    else:
        f = ease(p) if k == 4 else 1
        rect = (95 * f, 45 * f, 480 - 127 * f, 320 - 103 * f)
        zoom(im, "reference", rect, 60, 387, 960, 640)
        x = 60 + (206 - rect[0]) * 960 / (rect[2] - rect[0])
        y = 387 + (100 - rect[1]) * 640 / (rect[3] - rect[1])
        edge(
            im,
            round(x),
            round(y),
            round(80 * 960 / (rect[2] - rect[0])),
            round(24 * 640 / (rect[3] - rect[1])),
            GOLD,
            5,
        )
        ln(im, [(x, y + 24 * 640 / (rect[3] - rect[1])), (60, 1070)], GOLD, 3)
        im.paste(picture("reference", 960, 285, (206, 100, 286, 124), True), (60, 1070))
        if k == 5:
            box(im, 60 + round(954 * ease(p * 1.24)), 1070, 5, 285, GOLD)
        note(im, "원본  ·  눈금의 간격과 가장자리를 확인하세요")


SCENES = [intro, setup, mse, window, maps, learned, shifted, finish]


def wrap(s):
    words = s.split()
    f = font(49, "b")
    if f.getlength(s) < 960:
        return [s]
    candidates = [
        (" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))
    ]
    pairs = [q for q in candidates if max(map(f.getlength, q)) < 972]
    if pairs:
        return min(
            pairs,
            key=lambda q: (
                abs(f.getlength(q[0]) - f.getlength(q[1]))
                - (200 if q[0].endswith(",") else 0)
            ),
        )
    lines = [""]
    for word in words:
        if f.getlength((lines[-1] + " " + word).strip()) > 957:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    assert len(lines) <= 3
    return lines


@lru_cache(3)
def page(i):
    q = CUES[i]
    im = Image.new("RGB", (W, H), BG)
    heads(im, q)
    box(im, 60, 1480, 960, 2, LINE)
    lines = wrap(q["text"])
    for j, s in enumerate(lines):
        txt(
            im, 540, 1623 + 74 * (j - (len(lines) - 1) * 0.5), s, 49, INK, "b", "c", 969
        )
    txt(im, 60, 1822, "IQA  LAB", 31, SILVER, "m")
    txt(im, 1020, 1822, clock(DURATION), 32, SILVER, "m", "r")
    return im


def clock(t):
    return f"{int(t) // 60:02}:{int(t) % 60:02}"


def frame(i, t):
    q = CUES[i]
    s, k = q["scene"], q["index"]
    p = max(0, min(1, (t - q["start"]) / (q["end"] - q["start"])))
    im = page(i).copy()
    SCENES[s](im, k, p, t)
    # A playhead for each spoken thought, plus the overall playback position.
    box(im, 60, 1480, round(960 * p), 2, A)
    box(im, 358, 1817, 496, 7, LINE, 3)
    box(im, 358, 1817, round(496 * t / DURATION), 7, A, 3)
    txt(im, 335, 1822, clock(t), 32, A, "m", "r")
    return im


def proof():
    sheet = Image.new("RGB", (6 * 258, ((len(CUES) + 5) // 6) * 458), "#45565D")
    for i, q in enumerate(CUES):
        for p in [0.08, 0.74, 1]:
            im = frame(i, q["start"] + (q["end"] - q["start"]) * p)
            if p == 0.74:
                sheet.paste(im.resize((256, 455)), (258 * (i % 6), 458 * (i // 6)))
    sheet.save(WORK / "proof.jpg", quality=95)


if __name__ == "__main__":
    proof()
