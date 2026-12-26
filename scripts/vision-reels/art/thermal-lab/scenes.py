"""Thermal maps, numerical comparisons and message passing on the narration clock."""

import math

import numpy as np
from graphics import (
    BG,
    DATA,
    GOLD,
    HOT,
    INK,
    OUT,
    RAW,
    ST,
    TEAL,
    TOPIC,
    D,
    Image,
    ImageDraw,
    L,
    M,
    N,
    bars,
    board,
    box,
    circle,
    heat,
    legend,
    line,
    thermal,
    trace,
    txt,
)

NOTES = {
    68: [
        [
            "관찰 대상   /   열점 한 곳",
            "센서 간격 10 mm   ·   판 두께 3 mm",
            "더한 잡음의 표준편차 3°C",
        ],
        [
            "점 81개   ·   연결 144개",
            "가운데 센서의 이웃 4개",
            "모서리 센서의 이웃 2개",
        ],
        [
            "이웃 평균을 쓰는 선형 그래프 층",
            "목표   /   한 번 갱신한 뒤의 제곱 오차 최소화",
            "모든 센서에 같은 비율 적용",
        ],
        [
            "입력   /   첫 시험 지도의 가운데 점",
            "상하좌우 4개의 산술 평균",
            "모든 점을 동시에 갱신",
        ],
        [
            "학습 2,048장   ·   시험 256장",
            "평가점 20,736개   ·   낮을수록 좋음",
            "시험 RMSE   /   갱신 전",
            "시험 RMSE   /   한 번 갱신",
        ],
        [
            "학습한 비율 고정   ·   반복 횟수만 변경",
            "반복할수록 주변과 비슷해지는 온도",
            "32회 오차가 원래 잡음보다 큼",
        ],
        [
            "각 지도에서 최고 온도 하나씩 추출",
            "열점이 약해지는 부작용",
            "전체 오차의 최솟값은 1회에서 관측",
            "과열 감시   /   최고 온도도 함께 평가",
        ],
    ],
    69: [
        [
            "가상 센서판   /   9 × 9",
            "열점의 폭과 높이는 고정",
            "움직이는 중심   /   가로와 세로",
        ],
        [
            "열점 하나   ·   중심 위치만 변경",
            "기준 방법   /   칸마다 학습 평균 사용",
            "입력과 무관하게 같은 결과 출력",
        ],
        [
            "온도 지도 → 압축 → 복원",
            "81개 → 잠재 좌표 2개 → 81개",
            "첫 시험 지도   /   잠재 평균 표시",
        ],
        [
            "첫 시험 지도   ·   잠재 좌표 확대",
            "같은 입력에서 좌표 48쌍 추출",
            "학습 목표   /   복원 오차 + 분포 벌점",
        ],
        [
            "시험 시 잠재 평균으로 복원",
            "전체 시험 256장   ·   RMSE",
            "열점 1개   /   복원 오차 0.19°C",
        ],
        [
            "열점 중심 사이 40 mm",
            "첫 시험 쌍   /   왼쪽 열점이 사라짐",
            "열점 2개   /   복원 오차 5.07°C",
        ],
        [
            "열점 1개   ·   학습과 같은 조건",
            "열점 2개   ·   학습에서 제외한 조건",
            "복원할 모양이 바뀌면 다시 검증",
        ],
    ],
    70: [
        [
            "무작위 잡음   /   원본 없이 생성",
            "5 × 5 위치   ·   중심 간격 10 mm",
            "학습에 쓴 기준 모양 25가지",
        ],
        [
            "원래 신호를 줄이고 잡음을 더하기",
            "단계마다 새로운 잡음을 사용",
            "그림은 20~40°C 범위로 색상 제한",
        ],
        [
            "지도 25종   ·   단계 1~64",
            "입력   /   잡음 섞인 지도와 단계 번호",
            "잡음 예측의 평균 제곱 오차",
        ],
        [
            "역방향 생성   /   64 → 0",
            "매 단계의 예측으로 다음 상태 계산",
            "마지막 단계의 추가 잡음은 0",
        ],
        [
            "초기 잡음과 가중치를 동일하게",
            "오른쪽만 단계 입력을 반대로 변경",
            "같은 난수   ·   다른 생성 결과",
        ],
        [
            "가장 가까운 기준과의 RMSE",
            "생성 256장   ·   장별 오차를 평균",
            "정상 1.95°C   /   반전 6.38°C",
        ],
        [
            "기준별로 배정된 생성물 수   ·   총 256장",
            "가정   /   한 모양만 256번 복사",
            "모양의 유사성과 다양성을 함께 확인",
            "실제 온도를 예측하는 용도에는 별도 검증",
        ],
    ],
}[N]

scores = DATA["scores"]
if N == 68:
    CLEAN = RAW["target"][-256]
    neighbor = RAW["neighbor"][0]
    train = RAW["target"][:2048]
    observed = RAW["observed"][:2048]
    adj = RAW["adjacency"]
    diff = observed @ (adj / adj.sum(1, keepdims=True)).T - observed
    weights = np.linspace(0, 1, 101)
    errors = [float(np.mean((observed + w * diff - train) ** 2) * 400) for w in weights]
elif N == 69:
    target = RAW["target"]
    train = RAW["train"]
    avg = RAW["baseline"]
    cloud, mu, sigma, decoded = RAW["samples"], RAW["mu"], RAW["std"], RAW["decoded"]
    CLEAN = target[0, 0]
else:
    bank, forward, ids = RAW["bank"], RAW["forward"], RAW["ids"]
    CLEAN = ST[-1, 0, 0]


def pair(im, a, b, left, right, cy=340, size=430, spot=None):
    for x, name, field, c in [(248, left, a, M), (732, right, b, TEAL)]:
        txt(im, x, cy - size / 2 - 65, name, 41, c, "b", "m", 442)
        heat(im, x, cy, field, size, spot)


def indicator(im, start, end, u, y):
    x = 80 + 820 * u
    line(im, (80, y), (900, y), L, 9)
    line(im, (80, y), (x, y), TEAL, 9)
    circle(im, x, y, 14, TEAL)
    txt(im, 80, y + 53, start, 32, M, "mb")
    txt(im, 900, y + 53, end, 32, M, "mb")


def shot(im, k, u):
    angle = 0.42 + 0.19 * math.cos((k + u) / 3 * math.pi)
    if N == 68:
        f = CLEAN if k < 2 else ST[0, 0]
        label = ["열점 1개", "90 × 90 mm", "잡음을 더한 입력"][k]
    if N == 69:
        f = CLEAN if k == 0 else train[min(2047, int((k - 1 + u) * 8))]
        label = ["온도 지도", "중심 위치의 변화", "가로 x    ·    세로 y"][k]
    if N == 70:
        f = ST[0, 0, 0] if k == 0 else bank[min(24, int((k - 1 + u) * 12.5))]
        label = ["생성 출발점", "열점 위치 후보", "학습용 기준 지도"][k]
    p = board(im, f, angle, 0.64 + (k + u) * 0.065)
    if N == 70 and k == 1:
        for a, b in RAW["centers"]:
            x, y = p(a - 45, b - 45, 1.7)
            circle(im, x, y, 8, INK, BG, 2)
    if N == 68 and k == 1:
        l, r = p(-45, 49, 0), p(45, 49, 0)
        line(im, l, r, TEAL, 3)
        for x, y in [l, r]:
            line(im, (x, y - 10), (x, y + 10), TEAL, 4)
    txt(im, 490, 859, label, 42, INK)
    legend(im, 946)


def graph(im, s, k, u, t):
    if s == 1:

        def pos(j):
            return 134 + 89 * (j % 9), 87 + 89 * (j // 9)

        goal = 40 if k < 2 else 0
        for a, b in zip(*np.where(np.triu(adj) > 0)):
            line(im, pos(a), pos(b), L, 5)
        for j, c in enumerate(thermal(ST[0, 0])):
            circle(im, *pos(j), 21, tuple(c), "#637191", 3)
        for a in np.flatnonzero(adj[goal]):
            x, y = pos(a)
            gx, gy = pos(goal)
            line(im, (x, y), (gx, gy), TEAL, 4)
            v = (t * 0.64) % 1
            circle(im, x + v * (gx - x), y + v * (gy - y), 8, INK)
            circle(im, x, y, 24, None, TEAL, 4)
        circle(im, *pos(goal), 27, INK, BG, 6)
        txt(
            im,
            490,
            872,
            ["한 칸 거리만 연결", "가운데 점으로 모으기", "경계 밖의 점은 제외"][k],
            37,
            TEAL,
        )
        legend(im, 951)
    elif s == 2:
        pair(im, ST[0, 0], ST[1, 0], "갱신 전", "갱신 후", 254, 320)
        txt(im, 490, 498, "학습 지도 2,048장   /   평균 제곱 오차 (°C²)", 36)
        f = [0, u, 1][k]
        if k == 0:
            f = u * 0.30
        if k == 1:
            f = 0.30 + u * 0.70
        trace(im, errors, (0, 10), f, (104, 578, 794, 214))
        if k == 2:
            v = DATA["weight"]
            x = 104 + 794 * v
            line(im, (x, 580), (x, 792), GOLD, 4)
            circle(im, x, 792 - 214 * errors[70] / 10, 13, GOLD)
        for i, v in enumerate(["0", "50", "100"]):
            txt(im, 104 + 397 * i, 835, v, 32, M, "mb")
        txt(
            im,
            490,
            908,
            "이웃 평균의 비중 (%)"
            if k < 2
            else f"최소 오차 지점   /   이웃 {100 * DATA['weight']:.1f}%",
            39,
            TEAL,
        )
    elif s == 3:
        nodes = [40, 31, 39, 41, 49]
        for i in nodes[1:]:
            x = 490 + 237 * (i % 9 - 4)
            y = 356 + 231 * (i // 9 - 4)
            line(im, (x, y), (490, 356), L, 10)
            f = (t * 0.57) % 1
            circle(im, x + (490 - x) * f, y + (356 - y) * f, 14, TEAL)
            circle(im, x, y, 94, D, TEAL if k else L, 5)
            txt(im, x, y, f"{20 + ST[0, 0, i] * 20:.1f}", 49, INK, "mb")
        circle(im, 490, 356, 110, GOLD if k == 2 else TEAL)
        txt(im, 490, 356, f"{20 + ST[int(k == 2), 0, 40] * 20:.1f}", 61, BG, "mb")
        txt(im, 490, 737, "표시 단위  °C    /    소수 첫째 자리 반올림", 31, M)
        eq = [
            "자기 값   24.8°C",
            "이웃 평균   26.2°C",
            "24.8 × 0.30   +   26.2 × 0.70",
        ][k]
        txt(im, 490, 838, eq, 47, TEAL)
        if k == 2:
            txt(im, 490, 929, "약 25.8°C", 54, GOLD)
    elif s == 4:
        sample = round(u * 14) if k == 0 else 0
        pair(im, ST[0, sample], ST[1, sample], "잡음 포함", "1회 갱신", 300, 400)
        legend(im, 568)
        txt(im, 490, 673, "전체 점 RMSE  ·  °C", 37, M)
        bars(im, [("갱신 전", scores[0], M), ("1회", scores[1], TEAL)], 771, u, 4, show=max(0,k-1))
    elif s == 5:
        r = round([u, 1 + u * 31, 32][k])
        pair(im, CLEAN, ST[r, 0], "잡음 없는 기준", f"{r}회 갱신", 269, 337)
        legend(im, 494, 382)
        txt(im, 490, 589, f"시험 RMSE   /   {scores[r]:.2f}°C", 45, TEAL)
        trace(im, scores, (0, 4), r / 32, (106, 665, 786, 204))
        for j in range(5):
            txt(im, 106 + j * 196.5, 920, f"{j * 8}회", 33, M)
    else:
        r = 1
        pair(im, CLEAN, ST[r, 0], "잡음 없는 기준", f"{r}회 갱신", 272, 352)
        legend(im, 524, 395)
        txt(im, 490, 650, "지도별 최고 온도의 평균   /   256장", 37, M)
        bars(
            im,
            [("기준", DATA["true_peak"], GOLD), (f"{r}회", DATA["peaks"][r], TEAL)],
            764,
            u,
            40,
            fmt=".1f", show=min(k+1,2),
        )


def latent(im, s, k, u, t):
    if s == 1:
        j = round(18 * u) if k == 0 else 2 if k == 1 else 0
        pair(
            im,
            train[j] if k != 2 else CLEAN,
            avg,
            "입력 예시",
            "모든 입력의 복원값",
            362,
            426,
        )
        legend(im, 665)
        for m in range(7):
            heat(im, 109 + 127 * m, 838, train[(j + m) % len(train)], 108)
        txt(im, 490, 950, "학습에 쓴 온도 지도 중 7장", 32, M)
    if s == 2:
        pair(im, CLEAN, ST[0, 0], "입력 81개", "복원 81개", 248, 314)
        legend(im, 467, 358)
        for flip in [0, 1]:
            for j in range(7):
                a = (97 if not flip else 883, 609 + j * 45)
                b = (387 if not flip else 593, 682 + j % 2 * 122)
                line(im, a, b, L, 4)
                f = (t * 0.65) % 1
                if flip:
                    f = 1 - f
                circle(im, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 9, TEAL)
                circle(im, *a, 12, M)
        box(im, 357, 607, 266, 271, D, TEAL, 3)
        for j, v in enumerate(mu[0, 0]):
            txt(
                im,
                490,
                682 + j * 122,
                f"{v:+.2f}" if k == 2 else f"z{j + 1}",
                57,
                TEAL,
                "mb",
            )
        for a, label in zip([155, 490, 825], ["인코더", "잠재 좌표", "디코더"]):
            txt(im, a, 955, label, 36, M)
    if s == 3:
        txt(im, 257, 93, "잠재 분포 확대", 39, TEAL)
        txt(im, 736, 93, "좌표에서 복원", 39, INK)
        rect = (53, 177, 406, 406)
        x, y, w, h = rect
        box(im, *rect, D, L)
        for j in [1, 2, 3]:
            line(im, (x + j * w / 4, y), (x + j * w / 4, y + h), L)
            line(im, (x, y + h * j / 4), (x + w, y + h * j / 4), L)
        a, b = mu[0, 0]

        def dot(pt):
            return x + w / 2 + (pt[0] - a) * 810, y + h / 2 - (pt[1] - b) * 810

        sd = sigma[0, 0] * 810
        for r in [1, 2]:
            cx, cy = dot([a, b])
            ImageDraw.Draw(im).ellipse(
                (cx - sd[0] * r, cy - sd[1] * r, cx + sd[0] * r, cy + sd[1] * r),
                outline=M,
                width=3,
            )
        m = round(47 * u) if k == 0 else 47
        for q in cloud[: m + 1]:
            circle(im, *dot(q), 6, TEAL)
        idx = round(17 * u) if k == 1 else 0
        circle(im, *dot(cloud[idx] if k == 1 else [a, b]), 12, GOLD)
        heat(im, 735, 380, decoded[idx] if k == 1 else ST[0, 0], 406)
        txt(im, 256, 647, "두 축 모두 평균 ± 0.25", 30, M)
        legend_box(im, 735, 647)
        txt(im, 490, 760, f"평균  ({a:.2f},  {b:.2f})", 44, TEAL)
        txt(
            im,
            490,
            856,
            f"표준편차  ({sigma[0, 0, 0]:.3f},  {sigma[0, 0, 1]:.3f})",
            39,
            M,
        )
        txt(im, 490, 946, "학습 시 샘플링   /   시험 시 평균 사용", 34, GOLD)
    if s in (4, 5, 6):
        j = int(s == 5 or (s == 6 and k > 0))
        baseline = s == 4 and k == 1
        pair(
            im,
            target[j, 0],
            avg if baseline else ST[j, 0],
            f"입력  ·  열점 {j + 1}개",
            "학습 평균" if baseline else "두 좌표로 복원",
            316,
            408,
        )
        legend(im, 585, 444)
        txt(im, 490, 688, "전체 시험 RMSE   /   256장", 38, M)
        bars(
            im,
            [
                ("평균 지도", DATA["base"][j], M),
                ("두 좌표", scores[j], HOT if j else TEAL),
            ],
            786,
            u,
            6,
            show=k if s==4 else (0 if s==5 and k<2 else 2),
        )


def legend_box(im, x, y):
    im.paste(
        Image.fromarray(thermal(np.linspace(0, 1, 164))[None]).resize((164, 20)),
        (x - 82, y - 10),
    )
    txt(im, x - 98, y, "20°C", 30, M, "mb", "r")
    txt(im, x + 98, y, "40°C", 30, GOLD, "mb", "l")


def diffusion(im, s, k, u, t):
    if s in (1, 3):
        frames = forward if s == 1 else ST[:, 0, 0]
        j = round(
            ([0, 14, 49][k] + u * [14, 35, 15][k])
            if s == 1
            else ([0, 6, 55][k] + u * [6, 49, 9][k])
        )
        r = j if s == 1 else 64 - j
        txt(im, 490, 54, f"단계  {r:02}   /   64", 46, TEAL)
        heat(im, 490, 445, frames[j], 618)
        indicator(im, "0" if s == 1 else "64", "64" if s == 1 else "0", j / 64, 806)
        legend(im, 942)
    elif s == 2:
        if k == 0:
            f = round(u * 24)
            for j in range(25):
                x, y = 186 + 152 * (j % 5), 106 + 152 * (j // 5)
                heat(im, x, y, bank[j], 128)
                if j == f:
                    box(im, x - 70, y - 70, 140, 140, None, GOLD, 5)
            txt(im, 490, 851, "학습용 열점 위치 25곳", 37)
            legend(im, 945, 378)
        else:
            j = round(u * 48) + 8 if k == 1 else 56
            pair(
                im, bank[13], forward[j], "출발 무늬", f"단계 {j}의 입력 예시", 239, 303
            )
            legend(im, 464, 396)
            txt(im, 490, 544, "학습 중 잡음 예측 오차  ·  단위 없음", 35, M)
            losses = RAW["loss"]
            idx = trace(
                im,
                losses[:, 1],
                (0, 1.2),
                u * 0.32 if k == 1 else 0.32 + u * 0.68,
                (117, 630, 781, 206),
            )
            txt(
                im,
                490,
                928,
                f"가중치 갱신  {int(losses[idx, 0]):,} / 6,000회",
                38,
                TEAL,
            )
    elif s == 4:
        j = round([0, u * 64, 64][k])
        pair(im, ST[j, 0, 0], ST[j, 1, 0], "정상 순서", "번호 반전", 350, 426)
        legend(im, 658)
        txt(im, 490, 748, "신경망에 전달한 번호", 36, M)
        for x, v, c in [(245, 64 - j, TEAL), (735, 1 + j, HOT)]:
            txt(im, x, 866, f"{v:02}" if j < 64 else "완료", 76, c)
    elif s == 5:
        j = 0 if k < 2 else 1
        ix = int(ids[j, 0])
        pair(im, ST[-1, j, 0], bank[ix], "생성 예시", "가장 가까운 기준", 293, 392)
        legend(im, 559)
        txt(im, 490, 665, "256장의 평균 최근접 오차  ·  °C", 37, M)
        bars(im, [("정상", scores[0], TEAL), ("번호 반전", scores[1], HOT)], 772, u, 7, show=k)
    else:
        if k == 0:
            txt(im, 490, 68, "가장 가깝게 선택된 기준 위치  ·  장", 40, INK)
            for i, count in enumerate(DATA["counts"][0]):
                x, y = 182 + 154 * (i // 5), 221 + 151 * (i % 5)
                box(im, x - 72, y - 70, 144, 140, tuple(thermal(np.array(count / 28))))
                txt(im, x, y, str(count), 52, BG if count > 19 else INK, "mb")
            txt(im, 490, 946, "가로 x  →      세로 y  ↓      최다 28장", 36, M)
        else:
            if k == 1:
                pair(im, bank[12], bank[12], "매번 같은 출력", "기준 무늬", 348, 423)
                txt(im, 490, 722, "최근접 오차  0°C", 57, TEAL)
                txt(im, 490, 829, "서로 다른 모양은 하나뿐", 42, HOT)
            else:
                board(im, ST[-1, 0, 0], 0.58 - 0.19 * (k - 2 + u), 0.72)
                txt(im, 490, 848, "생성한 예시 한 장", 43, TEAL)
            legend(im, 944, 406)


def scene(s, k, u, t):
    im = Image.new("RGB", (980, 990), BG)
    if s == 0 and k == 0:
        if N == 68:
            pair(im, CLEAN, ST[0,0], "잡음 없는 기준", "잡음을 더한 입력", 410)
            hint = "같은 열점   /   주변의 온도 차이"
        elif N == 69:
            pair(im, CLEAN, avg, "열점 하나", "학습 지도 평균", 410)
            hint = "한 장의 위치와 여러 장의 평균"
        else:
            pair(im, ST[0,0,0], bank[0], "시작 잡음", "학습 무늬 예시", 410)
            hint = "같은 온도 범위로 표시한 두 입력"
        legend(im, 734)
        txt(im, 490, 895, hint, 41, TEAL)
    elif s == 0:
        shot(im, k, u)
    else:
        {68: graph, 69: latent, 70: diffusion}[N](im, s, k, u, t)
    return im


def poster():
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 68, 111, "AI CONCEPTS    /    THERMAL LAB", 40, TEAL, "mb", "l")
    txt(im, 1012, 111, f"{N}", 48, M, "mb", "r")
    line(im, (68, 188), (1012, 188), L, 5)
    txt(im, 65, 295, TOPIC["topic"], 53, TEAL, "b", "l")
    headings = {
        68: ["잡음을 지우다", "열점도 지웠다"],
        69: ["온도 81개를", "숫자 둘로 줄이면?"],
        70: ["잡음에서 열점을", "그리는 법"],
    }[N]
    for j, item in enumerate(headings):
        txt(im, 60, 461 + j * 150, item, 114, INK, "b", "l", 970)
    board(im, CLEAN, 0.51, 0.72, center=(540, 1113), scale=7.72)
    legend(im, 1570, 470)
    line(im, (68, 1690), (1012, 1690), L, 4)
    txt(im, 67, 1788, TOPIC["tag"], 44, TEAL, "mb", "l", 930)
    im.save(OUT / "overview.preview.jpg", quality=96)
