"""Three engineering plates generated from the unrounded, archived arrays."""

from base import (
    ACCENTS,
    ERRORS,
    HOT,
    INK,
    MEANS,
    MODELS,
    NAMES,
    OBS,
    OUT,
    PALE,
    PAPER,
    POINTS,
    REF,
    TEAL,
    WARM,
    WORK,
    L,
    M,
    axial,
    box,
    circle,
    dot,
    legend,
    line,
    measure,
    poly,
    rig,
    stamp,
    temp_rgba,
    txt,
)
from PIL import Image


def sheet(n, title, sub):
    p = Image.new("RGB", (3000, 1750), PAPER)
    txt(
        p,
        82,
        85,
        f"FIG. {n:02d}     /     PHYSICS-INFORMED NEURAL NETWORKS",
        42,
        TEAL,
        "mb",
        "l",
    )
    txt(p, 2918, 85, sub, 42, M, "mono", "r")
    line(p, (82, 152), (2918, 152), INK, 6)
    txt(p, 82, 265, title, 83, INK, "b", "l", 2820)
    return p


def label(p, x, y, id_, title, col=INK):
    stamp(p, x, y - 36, id_, col, 48)
    txt(p, x + 121, y, title, 52, col, "b", "l")


def save(p, n, caption):
    line(p, (80, 1608), (2920, 1608), L, 4)
    txt(p, 80, 1672, caption, 43, M, "r", "l", 2840)
    p.save(OUT / f"figure-{n}.png", dpi=(400, 400))
    p.resize((1020, 595), Image.Resampling.LANCZOS).save(
        WORK / f"fig{n}.jpg", quality=96, subsampling=0
    )


def geometry():
    p = sheet(
        1, "온도계 세 개로 관찰한 금속 막대의 냉각", "SYNTHETIC DATA   /   1D HEAT FLOW"
    )
    label(p, 81, 411, "A", "가상 실험 장치")
    p.paste(rig(1610, 834, 20, 44, 150, 0, 0, 4), (80, 500))
    txt(p, 885, 1419, "길이 100 mm     /     양 끝 20°C     /     옆면 단열", 49, INK)
    txt(p, 885, 1521, "센서 위치     20, 50, 80 mm", 44, M, "r")
    label(p, 1821, 411, "B", "위치와 시각에 따른 기준 온도")
    x = 1950
    y = 530
    w = 894
    h = 734
    field = Image.fromarray(temp_rgba(REF[::-1])).resize(
        (w, h), Image.Resampling.BICUBIC
    )
    p.paste(field, (x, y))
    for j in range(6):
        txt(p, x + j * w / 5, y + h + 62, j * 20, 42, M, "mb")
        txt(p, x - 35, y + h - j * h / 5, j * 4, 42, M, "mb", "r")
    txt(p, 1780, 530, "초", 39, M)
    txt(p, 2397, 1418, "위치 / mm", 42, M)
    legend(p, 2022, 1480, 750, 38)
    txt(p, 1890, 1500, "°C", 43, M, "mb")
    line(p, (x, y + 0.7 * h), (x + w, y + 0.7 * h), PAPER, 5)
    for a, b, _ in OBS:
        dot(p, x + w * a / 100, y + h - b * h / 20, INK, 17)
    txt(p, 2397, 698, "정답을 가려 둔 구간", 48, PAPER)
    txt(p, 2676, 994, "6초", 42, PAPER)
    save(
        p,
        1,
        "그림 A는 3D 렌더링이다. B의 검은 점은 학습에 사용한 온도 18개다. 흰 선 위쪽의 온도는 해석식으로 구해 평가에만 썼다.",
    )


def loss():
    p = sheet(
        2, "온도 정답을 모르는 곳에서도 방정식을 검사한다", "TRAINING   /   SEED 570"
    )
    label(p, 82, 417, "A", "온도 기록과 방정식 검사점")
    label(p, 1615, 417, "B", "한 점에서 계산한 잔차")
    x = 258
    y = 568
    w = 1125
    h = 762
    box(p, x, y, w, h, PALE)
    for j in range(6):
        xx = x + w * j / 5
        yy = y + h - h * j / 5
        line(p, (xx, y), (xx, y + h), L, 3)
        line(p, (x, yy), (x + w, yy), L, 3)
        txt(p, xx, y + h + 62, 20 * j, 40, M, "mb")
        txt(p, x - 32, yy, j * 4, 40, M, "mb", "r")
    txt(p, 105, 555, "초", 40, M)
    line(p, (x, y + 0.7 * h), (x + w, y + 0.7 * h), M, 4)
    for a, b in POINTS:
        dot(p, x + w * a / 100, y + h - h * b / 20, TEAL, 11)
    for a, b, _ in OBS:
        dot(p, x + w * a / 100, y + h - h * b / 20, HOT, 18)
    xx = x + 0.4 * w
    yy = y + 0.4 * h
    circle(p, xx, yy, 27, None, INK, 6)
    line(p, (xx - 22, yy - 19), (xx - 113, yy - 107), INK, 4)
    box(p, xx - 370, yy - 169, 391, 71, INK)
    txt(p, xx - 175, yy - 133, "40 mm  /  12 s", 41, PAPER, "mb")
    txt(p, 820, 1469, "위치 / mm", 41, M)
    for j, (tag, color) in enumerate(
        [("온도 기록 18개", HOT), ("방정식 검사점 256개", TEAL)]
    ):
        dot(p, 327 + 543 * j, 1548, color, 19)
        txt(p, 377 + 543 * j, 1548, tag, 43, color, "b", "l")
    val, dt, dxx = measure(40, 12)
    line(p, (1515, 407), (1515, 1544), L, 3)
    box(p, 1615, 529, 1296, 186, INK)
    txt(p, 2263, 622, f"T(40 mm, 12 s) = {val:.2f} °C", 58, PAPER, "mb")
    for j, (s, v) in enumerate(
        [
            ("시간 변화율", f"{dt:+.4f} °C/s"),
            ("공간 이차 미분", f"{dxx:+.6f} °C/mm²"),
            ("열확산율을 곱한 값", f"{80 * dxx:+.4f} °C/s"),
        ]
    ):
        y = 836 + j * 159
        txt(p, 1615, y, s, 47, INK, "b", "l")
        txt(p, 2900, y, v, 50, TEAL, "mb", "r")
        line(p, (1615, y + 77), (2900, y + 77), L, 3)
    txt(p, 2263, 1323, "시간 변화율에서 세 번째 값을 뺀다", 46, M)
    box(p, 1615, 1421, 1296, 139, WARM)
    txt(p, 2263, 1490, f"잔차     {dt - dxx * 80:+.4f} °C/s", 57, HOT)
    save(
        p,
        2,
        "열확산율은 80 mm²/s다. B는 학습을 마친 모델을 별도의 예시 좌표에서 미분한 결과다. 훈련에는 무차원화한 잔차를 사용했다.",
    )


def results():
    p = sheet(
        3,
        "열확산율을 절반으로 넣자 오차가 더 커졌다",
        "TEST   /   6,930 POINTS PER RUN",
    )
    label(p, 82, 414, "A", "한가운데의 온도 변화  ·  첫 실행")
    label(p, 1607, 414, "B", "6초 이후의 평균 절대 오차")
    x = 205
    y = 649
    w = 1172
    h = 680
    axial(p, x, y, w, h, sz=42, lo=20)
    txt(p, x, y - 76, "온도 / °C", 40, M, "r", "l")
    txt(p, x + w, y - 76, "점선 오른쪽은 시험 구간", 40, M, "r", "r")
    for j, arr in enumerate(MODELS):
        poly(p, x, y, w, h, arr[:, 50], 80, ACCENTS[j], 1, 14, 20)
    for i, v in enumerate(REF[:, 50]):
        if i % 2 == 0:
            circle(p, x + w * i / 100, y + h * (80 - v) / 60, 5, INK)
    for a, b, v in OBS:
        if a == 50:
            dot(p, x + w * b / 20, y + h * (80 - v) / 60, INK, 19)
    txt(p, 788, 1479, "시간 / 초", 42, M)
    txt(p, 790, 1551, "큰 점은 온도 기록, 작은 점은 기준 온도다.", 40, M, "r")
    line(p, (1516, 402), (1516, 1541), L, 3)
    for j, c in enumerate(ACCENTS):
        y = 604 + j * 309
        txt(p, 1607, y, NAMES[j], 50, c, "b", "l")
        value = MEANS[j, 1]
        txt(
            p,
            2903,
            y,
            f"{value:.3f} °C" if j == 1 else f"{value:.2f} °C",
            62,
            c,
            "mb",
            "r",
        )
        for k in range(7):
            x = 1651 + 198 * k
            line(p, (x, y + 65), (x, y + 223), L, 3)
            if j == 2:
                txt(p, x, y + 276, k, 41, M, "mono")
        for i, err in enumerate(ERRORS[j]):
            dot(p, 1651 + err * 198, y + 80 + i * 33, c, 16)
        x = 1651 + 198 * value
        line(p, (x, y + 63), (x, y + 225), c, 5)
    save(
        p,
        3,
        "A의 청록색 예측은 기준과 거의 겹친다. B는 가로축 단위가 °C이며 점은 초기값별 오차, 세로선은 다섯 번의 평균이다.",
    )


if __name__ == "__main__":
    geometry()
    loss()
    results()
