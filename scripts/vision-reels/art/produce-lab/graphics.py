"""Coordinate-locked annotations, derived directly from the stored measurements."""

import sys, json
from functools import lru_cache
from math import sin, pi
from PIL import Image, ImageDraw, ImageOps
import numpy as np
from voice_track import HERE, WORK

sys.path.append(str(HERE.parent / "sensor-lab"))
from ink import txt, font, line, box, circle, arrow, ease

SITE = HERE.parents[4] / "ai-concepts/media/vision"
TOPICS = {
    int(n): v for n, v in json.loads((HERE / "topics.json").read_text("utf8")).items()
}
ROWS = {
    int(n): v for n, v in json.loads((WORK / "results.json").read_text("utf8")).items()
}
Z = np.load(WORK / "arrays.npz")
BG = "#101D26"
RULE = "#344653"
INK = "#FCF5E7"
MUTE = "#AFC3CB"
GOLD = "#FFE16D"
BLUE = "#58EBFF"
MINT = "#68E3BA"
RED = "#FF946B"
LABELS = ["OBSERVE", "INPUT", "METHOD", "TEST", "INSPECT", "ANSWER"]
SOURCE = "Scott Bauer  /  USDA ARS   ·   K9188-1"


def condition(n, j):
    v = ROWS[n][j]["param"]
    return {
        71: f"{v}°",
        72: f"σ {v} px",
        73: "전체" if v is None else f"< {v}",
        74: f"{v} px",
        75: f"{v}단계",
    }[n]


def metric(n, r):
    if n == 71:
        return r["error"][0]
    return r["wrong" if n in (73, 74) else "correct"]


def value(n, r):
    v = metric(n, r)
    return f"{v:.2f}" if n == 71 else str(v)


def detail(n, j):
    r = ROWS[n][j]
    if n == 71:
        return f"최고 상관  {r['peak']:.3f}"
    if n == 72:
        return f"반경 3 px 안에 재검출   {r['correct']} / 32"
    if n == 73:
        return f"남긴 {r['kept']}쌍   ·   정답 {r['correct']}쌍"
    if n == 74:
        return f"채택 {r['kept']}쌍   ·   정답 {r['correct']}쌍"
    return f"추적 성공   {r['correct']} / 32"


@lru_cache(60)
def photo(n, j=-1):
    return Image.fromarray(Z["source" if j < 0 else f"frame{n}_{j}"][:, :, ::-1])


def marker(im, x, y, kind=0, r=33):
    for c, w in [(BG, 11), ((GOLD, BLUE)[kind], 6)]:
        if not kind:
            circle(im, x, y, r, None, c, w)
        else:
            line(im, (x - r, y), (x + r, y), c, w)
            line(im, (x, y - r), (x, y + r), c, w)


def annotated(n, j, side, zoom=False):
    i = TOPICS[n]["idx"]
    r = ROWS[n][max(j, 0)]
    a, b = (r["points"][i], None) if j < 0 else (r["target"][i], r["output"][i])
    size = 480 if not zoom else {71: 480, 72: 130, 73: 300, 74: 100, 75: 150}[n]
    if n == 75 and j >= 0:
        b_center = ROWS[75][0]["output"][i]
    else:
        b_center = b
    left, top = [
        min(480 - size, max(0, round(t - size / 2)))
        for t in (a if b is None else np.mean([a, b_center], axis=0))
    ]
    im = (
        photo(n, j)
        .crop((left, top, left + size, top + size))
        .resize((side, side), Image.Resampling.LANCZOS)
    )

    def xy(point):
        return tuple(
            ((np.array(point) - [left, top] + 0.5) * side / size - 0.5)
            .round()
            .astype(int)
            .tolist()
        )

    if b is not None:
        if np.linalg.norm(np.subtract(xy(a), xy(b))) > 60:
            line(im, xy(a), xy(b), BG, 8)
            line(im, xy(a), xy(b), INK, 3)
        marker(im, *xy(b), 1, max(16, side // 37))
    marker(im, *xy(a), 0, max(23, side // 26))
    return im


def left(p, x, y, s, sz=40, c=INK, width=960):
    txt(p, x, y, s, sz, c, "b", "l", width)


def right(p, x, y, s, sz=40, c=INK, width=960):
    txt(p, x, y, s, sz, c, "b", "r", width)


def mid(p, y, s, sz=42, c=INK):
    txt(p, 540, y, s, sz, c, "b", "m", 948)


def head(p, n, s, title):
    left(p, 60, 88, f"AI CONCEPTS    /    {n}", 35, MINT)
    right(p, 1020, 88, TOPICS[n]["en"], 35, MUTE, 595)
    line(p, (60, 149), (1020, 149), RULE, 3)
    left(p, 60, 211, f"0{s + 1}    {LABELS[s]}", 32, MINT)
    right(p, 1020, 211, "딸기 표면 실험", 33, MUTE)
    left(p, 56, 313, title, 67)


def legend(p, n):
    marker(p, 90, 1407, 0, 22)
    left(p, 136, 1407, "정답 위치", 38, GOLD)
    marker(p, 534, 1407, 1, 21)
    left(
        p,
        578,
        1407,
        {
            71: "최고점",
            72: "가장 가까운 검출점",
            73: "첫 후보",
            74: "연결 후보",
            75: "추적 위치",
        }[n],
        38,
        BLUE,
        433,
    )


@lru_cache(48)
def observation(n, j):
    p = Image.new("RGB", (1080, 1080), BG)
    p.paste(annotated(n, j, 870, True), (105, 85))
    left(
        p,
        105,
        32,
        ["회전 사진", "흐림 적용", "회전 사진", "회전 사진", "오른쪽 이동"][n - 71],
        36,
        MUTE,
    )
    right(
        p,
        975,
        32,
        condition(n, j) if n < 73 else ["35°", "35°", f"32 px  /  {j}단계"][n - 73],
        39,
        INK,
    )
    return p


def contrast(p, n, j):
    p.paste(observation(n, j), (0, 367))
    legend(p, n)


def crops(p, n, j):
    for x, key, label in [(60, -1, "입력 사진"), (554, j, "비교 사진")]:
        p.paste(annotated(n, key, 466, True), (x, 462))
        left(p, x, 408, label, 37, MUTE)
    legend(p, n)


@lru_cache(40)
def maps(n, j):
    if n == 71:
        field = Z[f"corr{ROWS[n][j]['param']}"]
        a = np.uint8(np.clip((field + 0.2) * 260, 0, 255))
        return ImageOps.colorize(Image.fromarray(a), BG, GOLD, "#187A85")
    if n == 72:
        sigma = ROWS[n][j]["param"]
        field = np.maximum(Z[f"harris{sigma}"], 0)
        return ImageOps.colorize(
            Image.fromarray(np.uint8(255 * (field / field.max()) ** 0.26)),
            BG,
            GOLD,
            "#187A85",
        )


def mechanism(p, n, s, k, u):
    i = TOPICS[n]["idx"]
    j = TOPICS[n]["failure"]
    r = ROWS[n][j]
    if s == 1:
        crops(p, n, j)
        words = {
            71: [
                "원본에서 자른 기준 조각",
                "61 × 61 px",
                "조각 방향 고정  /  사진만 회전",
                "정답 = 원본 중심을 회전한 위치",
            ],
            72: [
                "검사 창을 옮겨 밝기 비교",
                "평탄한 곳  /  변화 작음",
                "경계 방향  /  변화 작음",
                "두 방향 모두 변하는 지점",
            ],
            73: [
                "사진 회전  35°",
                "주변 밝기로 방향 추정",
                "방향에 맞춰 밝기 쌍 비교",
                "특징점 하나  /  256비트",
            ],
            74: [
                "ORB  /  후보 400쌍",
                "반복 무늬가 만든 오연결",
                "실제 회전각  35°",
                "채점 기준  /  정답과 3 px 이내",
            ],
            75: [
                "실제 이동  +32 px",
                "출발점 32개",
                "고정 창  21 × 21 px",
                "같은 지점의 밝기 유지 가정",
            ],
        }[n]
        mid(p, 1010, words[k], 42, MINT)
        if n == 71:
            a, b = Z["template"], np.array(photo(n, j).convert("L"))
            x, y = r["output"][i]
            for cx, f in [(388, a), (692, b[y - 30 : y + 31, x - 30 : x + 31])]:
                p.paste(Image.fromarray(f).resize((222, 222)), (cx - 111, 1080))
            txt(p, 540, 1186, "↔", 44, INK)
        elif n == 73:
            bits = np.unpackbits(Z["descriptors1"][i])
            for t, bit in enumerate(bits):
                box(
                    p,
                    98 + 28 * (t % 32),
                    1087 + 28 * (t // 32),
                    23,
                    23,
                    BLUE if bit else RULE,
                )
        elif n == 74:
            for t in range(0, 400, 8):
                a, b = r["target"][t], r["output"][t]
                if r["error"][t] < 3:
                    continue
                if not all(0 < v < 480 for v in a):
                    continue
                line(
                    p,
                    (300 + a[0], 1072 + a[1] * 0.51),
                    (300 + b[0], 1072 + b[1] * 0.51),
                    RED,
                    3,
                )
            right(p, 1000, 1200, "오차선 일부", 30, RED, 195)
        elif n == 72:
            for t in range(3):
                x = 140 + t * 305
                box(p, x, 1094, 180, 180, "#6F828E")
                if t:
                    box(p, x + 90, 1094, 90, 180 if t == 1 else 90, INK)
                box(p, x + 51, 1101 + round(84 * u), 78, 78, None, GOLD, 6)
            mid(
                p,
                1331,
                "모식도    /    평탄면              경계              모서리",
                30,
                MUTE,
            )
        else:
            for x in [240, 650]:
                box(p, x, 1080, 220, 220, None, RULE, 4)
            arrow(p, (353, 1189), (754, 1189), MINT, 6)
            circle(p, 353 + 401 * u, 1189, 12, GOLD)
            mid(p, 1251, "32 px", 34)
        return
    if n in (71, 72):
        j = 3 if n == 71 else 0
        left(p, 60, 432, "흑백 입력", 39, MUTE)
        left(p, 555, 432, "정규화 상관" if n == 71 else "해리스 반응", 39, MUTE)
        p.paste(photo(n, j).convert("L").resize((462, 462)), (60, 495))
        a = maps(n, j)
        p.paste(a.resize((462, 462)), (555, 495))
        if n == 71:
            x, y = ROWS[n][3]["output"][0]
            xx = round(60 + (x + 0.5) * 462 / 480)
            yy = round(495 + (y + 0.5) * 462 / 480)
            box(p, xx - 29, yy - 29, 58, 58, None, BLUE, 5)
            marker(
                p,
                555 + (x - 30 + 0.5) * 462 / 420,
                495 + (y - 30 + 0.5) * 462 / 420,
                1,
                16,
            )
            formulas = [
                "61 × 61 px  →  420 × 420곳",
                "A = 조각 − 조각 평균",
                "Σ(A × B) / (‖A‖ × ‖B‖)",
                "가장 높은 점수의 위치 선택",
            ]
            hint = "B도 해당 창에서 평균을 뺀 값"
        else:
            if k >= 2:
                for x, y in Z["picks0"]:
                    circle(
                        p, 555 + x * 462 / 480, 495 + y * 462 / 480, 9, None, BLUE, 3
                    )
            formulas = [
                "가로·세로 변화의 제곱과 곱",
                "det(M) − 0.04 × tr(M)²",
                "주변보다 높은 지점 선택",
                "최소 간격 18 px   /   32개",
            ]
            hint = "M은 창 안의 밝기 기울기를 모은 행렬"
        mid(p, 1080, formulas[k], 50)
        mid(p, 1218, hint, 36, MUTE)
        mid(p, 1380, "오른쪽 지도   /   노란색일수록 높은 값", 36, GOLD)
    elif n == 73:
        d1 = Z["descriptors1"][i]
        idx = Z["neighbors"][i]
        d2 = Z["descriptors2"]
        a, b = Z["distances"][i].astype(int)
        for row, d in enumerate([d1, d2[idx[0]], d2[idx[1]]]):
            y = 429 + 246 * row
            left(p, 63, y, ["원본", "첫 후보", "둘째 후보"][row], 39)
            if row and k >= 1:
                right(p, 1017, y, f"다른 비트   {a if row == 1 else b}개", 39, RED)
            for t, (bit, ref) in enumerate(zip(np.unpackbits(d), np.unpackbits(d1))):
                box(
                    p,
                    63 + 15 * (t % 64),
                    y + 52 + 33 * (t // 64),
                    12,
                    29,
                    RED if bit != ref else BLUE if bit else RULE,
                )
        mid(p, 1195, "주황은 원본과 다른 자리", 38, RED)
        mid(
            p,
            1356,
            f"{a} ÷ {b} ≈ {a / b:.2f}" if k >= 2 else "거리 = 서로 다른 비트 수",
            53,
        )
    elif n == 74:
        left(p, 60, 425, "원본", 37, MUTE)
        left(p, 555, 425, "회전한 사진", 37, MUTE)
        for x, key in [(60, -1), (555, 3)]:
            p.paste(photo(n, key).resize((462, 462)), (x, 490))
        for t in [0, 1] if k < 2 else [0, 1, 2, 10, 21, 35, 39, 74, 129, 204, 264, 355]:
            a, b = r["points"][t], r["output"][t]
            x, y = 60 + a[0] * 462 / 480, 490 + a[1] * 462 / 480
            v, w = 555 + b[0] * 462 / 480, 490 + b[1] * 462 / 480
            col = BLUE if k < 3 or r["keptMask"][t] else GOLD
            line(p, (x, y), (v, w), BG, 8)
            line(p, (x, y), (v, w), col, 3)
            circle(p, x, y, 9, col, BG, 2)
            circle(p, v, w, 9, col, BG, 2)
        mid(
            p,
            1070,
            [
                "후보에서 두 쌍 추출",
                "회전  +  이동  +  균일 확대",
                "모형 위치와 후보의 거리",
                "허용 거리 안의 쌍이 가장 많은 식",
            ][k],
            46,
        )
        mid(p, 1230, "실제 후보를 사용한 절차 예시", 37, MUTE)
        mid(
            p,
            1370,
            "파랑은 채택, 노랑은 제외  /  40 px"
            if k == 3
            else "가설 하나에 필요한 대응 2쌍",
            36,
            BLUE,
        )
    else:
        for j in range(4):
            y = 410 + 230 * j
            w = 480 // (2**j)
            a = photo(n).convert("L").resize((w, w))
            p.paste(a.resize((195, 195), Image.Resampling.NEAREST), (62, y))
            left(p, 313, y + 42, f"{w} × {w} px", 38)
            if j == 0 or k >= 2:
                arrow(p, (313, y + 133), (313 + 512 / (2**j), y + 133), MINT, 7)
                right(p, 1010, y + 132, f"{32 // (2**j)} px", 42, MINT)
            if k == 3 and j == 3 - min(3, int(u * 4)):
                box(p, 55, y - 7, 209, 209, None, GOLD, 5)
        mid(p, 1405, "단계별 이동량  /  입력 해상도 기준", 36, MUTE)


def bars(p, n, k):
    meta = TOPICS[n]
    rows = ROWS[n]
    top = {71: 240, 72: 32, 73: 130, 74: 24, 75: 32}[n]
    left(p, 60, 446, meta["variable"], 38, MUTE)
    right(p, 1020, 446, meta["metric"], 41, INK)
    for j, r in enumerate(rows):
        y = 567 + j * 168
        col = MINT if j == k else MUTE
        left(p, 60, y, condition(n, j), 43, col, 250)
        box(p, 321, y - 24, 495, 48, RULE)
        if j <= k:
            width = round(495 * metric(n, r) / top)
            if width:
                box(p, 321, y - 24, width - 1, 48, col)
        right(p, 1020, y, value(n, r) if j <= k else "?", 45, col, 193)
    left(p, 321, 1150, "0", 30, MUTE)
    right(p, 816, 1150, str(top), 30, MUTE)
    mid(p, 1260, detail(n, k) if n != 71 else "정답까지의 직선거리", 48, MINT)
    mid(
        p,
        1398,
        [
            "한 지점  /  회전한 정답 좌표와 비교",
            "원본 32개  /  가까운 점이 있으면 인정",
            "전체 400쌍  /  정답과 3 px 초과",
            "전체 400쌍  /  정답과 3 px 초과",
            "원본 32개  /  추적 유효 및 3 px 이내",
        ][n - 71],
        34,
        MUTE,
    )


def inspect(p, n, k):
    j = TOPICS[n]["failure"]
    if n == 75 and k > 0:
        p.paste(photo(n, 3).resize((830, 830)), (125, 407))
        for i, ok in enumerate(ROWS[n][3]["hit"]):
            x, y = ROWS[n][3]["target"][i]
            circle(
                p,
                125 + x * 830 / 480,
                407 + y * 830 / 480,
                11 if ok else 25,
                BLUE if ok else None,
                BG if ok else GOLD,
                4,
            )
        mid(p, 1367, "파란 점은 성공   /   노란 원은 실패", 39)
        return
    if n == 71:
        for v in range(2):
            x = 60 + v * 494
            p.paste(annotated(n, 2 + v, 466), (x, 497))
            left(p, x, 430, condition(n, 2 + v), 43)
            txt(
                p,
                x + 233,
                1080,
                f"{ROWS[n][2 + v]['peak']:.3f}" if k > v else "?",
                67,
                MINT,
            )
        mid(p, 1235, "최고 상관 점수", 40)
        legend(p, n)
        return
    crops(p, n, j)
    if n == 72:
        word = ["처음 선택한 자리", "가우스 흐림  σ = 2 px", "두 사진 모두 32개 검출"][
            k
        ]
    elif n == 73:
        word = [
            "어떤 점까지 버렸을까?",
            "전체  /  정답 275쌍",
            "비율 < 0.55   /   정답 180쌍",
        ][k]
    elif n == 74:
        i = TOPICS[n]["idx"]
        word = [
            "허용 거리 40 px  /  통과",
            f"모형과 후보  {Z['residual40'][i]:.2f} px",
            f"정답과 후보  {ROWS[74][3]['error'][i]:.2f} px",
        ][k]
    else:
        word = "더 작은 화면에서 시작한다면?"
    mid(p, 1150, word, 49, MINT)
