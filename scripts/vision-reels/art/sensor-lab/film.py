"""Single Korean full episode per topic. The measured narration fixes every cut."""

import json
import math
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import av
import numpy as np
import numpy as np
from bench import readings, shot
from graphs import panel, path, score, value
from imageio_ffmpeg import get_ffmpeg_exe
from ink import (
    BG,
    INK,
    MINT,
    PAPER,
    TEAL,
    D,
    L,
    M,
    box,
    circle,
    ease,
    font,
    line,
    middle,
    stamp,
    txt,
)
from lesson import HERE, SITE, WORK, meta, read, cuts
from mechanism import blank, caption, chain, mechanism
from PIL import Image

ACT = {
    58: "intro source flow setup input chain m0 fit1 m1 m2 fit2 chain raw s2 s3 fit1 fit2 end",
    59: "intro source flow setup input chain m0 m1 m2 fit1 fit1 fit0 raw s2 s3 fit2 m2 end",
    60: "intro source flow setup input learn0 m0 m1 m2 chain learn1 learn2 raw s1 s3 fit2 fit0 end",
    61: "intro source flow setup input chain m0 m0 m2 m2 chain fit1 raw s2 s3 fit1 fit2 end",
    62: "intro source flow setup input fit0 m0 m1 m2 fit0 fit1 fit2 truth s2 s3 fit2 m1 end",
    63: "intro source flow setup input fit0 m0 m1 fit1 trees trees fit2 s1 s3 fit2 fit2 extra end",
    64: "intro source flow setup input chain m0 m1 m2 m2 flow fit2 s1 s3 fit2 fit2 fit1 end",
    65: "intro source flow setup m0 chain m1 m1 m2 chain m2 fit2 fit0 s2 s3 fit1 fit2 end",
    66: "intro source flow setup input fit2 m0 m1 m2 m2 fit2 flow s1 s2 s3 fit2 fit0 end",
    67: "intro source flow setup m0 input m0 m1 m2 fit1 fit1 s1 s2 flow fit1 fit2 s3 end",
}
DETAIL = {
    58: [
        "센서 기록 161개",
        "위치와 속도를 함께 추적",
        "움직임 가정에 따른 추적 차이",
        "0.05초씩 이동",
        "예상과 관측의 차이",
        "칼만 이득으로 위치와 속도를 갱신",
    ],
    59: [
        "13곳을 측정한 가상 표면",
        "커널로 위치 사이의 관계 계산",
        "길이 척도 비교",
        "기준판 100 mm",
        "높이 편차를 마이크로미터로 표시",
        "관측하지 않은 188곳에서 평가",
    ],
    60: [
        "가상 표면의 미세 무늬",
        "위치를 주기적인 신호로 변환",
        "세 가지 입력 조합 비교",
        "실제보다 크게 표시한 굴곡",
        "61곳으로 학습하고 180곳에서 시험",
        "신경망 입력 칸 9개 중 일부만 사용",
    ],
    61: [
        "합성 변위 자료 240장",
        "기록이 가장 크게 퍼지는 축",
        "주성분의 개수에 따른 복원",
        "세로 변위를 확대해 표시",
        "160장으로 평균과 축을 계산",
        "나머지 80장에서 잡음 없는 높이와 비교",
    ],
    62: [
        "세 가지 운전 조건",
        "가까운 중심에 배정하고 다시 평균",
        "단위와 군집 수의 영향",
        "회전수와 전류 180쌍",
        "숫자의 단위가 결과를 바꿉니다",
        "점 하나가 한 번의 운전 기록",
    ],
    63: [
        "잡음을 더한 소비 전력",
        "기록을 다시 뽑아 여러 나무를 학습",
        "알려진 구간과 범위 밖을 구분",
        "회전수에 따라 바뀌는 전력",
        "약 1,540 rpm에서 전력 증가",
        "2,000 rpm 오른쪽은 학습 범위 밖",
    ],
    64: [
        "두 센서의 관계가 바뀐 기록",
        "평균 경로가 짧으면 이상 점수 증가",
        "상위 스무 개에서 발견한 수",
        "정상 500건으로 모델 학습",
        "시험 200건 중 20건은 합성 이상",
        "바꾼 기록의 번호는 채점에만 사용",
    ],
    65: [
        "감쇠 진동의 위치와 속도",
        "학습한 가속도로 움직임을 적분",
        "같은 가중치에 다른 적분 방법",
        "처음 2초의 두 상태를 함께 관측",
        "위치와 속도를 상태로 사용",
        "시간이 흐를수록 중심으로 접근",
    ],
    66: [
        "양 끝을 받친 길이 1 m의 보",
        "입력 함수와 좌표를 두 갈래로 처리",
        "측정 위치의 수를 바꿔 학습",
        "처짐을 확대해 표시",
        "시험용 하중 80개 중 첫 사례",
        "하중이 달라지면 처짐도 달라집니다",
    ],
    67: [
        "전력 예측에 구간을 붙이는 방법",
        "보정 기록으로 구간의 폭을 결정",
        "부하가 바뀌면 포함률도 변화",
        "학습 300개  ·  보정 199개  ·  시험 500개",
        "보정 단계에서 모델 가중치는 고정",
        "시험 기록은 보정에 사용하지 않습니다",
    ],
}
PARTS = ["QUESTION", "OBSERVATIONS", "MECHANISM", "MODEL", "COMPARISON", "LIMITS"]
FR = 24


# Keys are the original camera shot and the sentence within that shot.
# A result stays hidden until its own line. Retain a common scale across reveals.
REVEALS = {
    58: {13: "s1 s2", 15: "turn turn turn"},
    59: {13: "s1 s2"},
    60: {12: "config config", 13: "raw s1", 14: "s2 s3"},
    61: {13: "s1 s2"},
    62: {13: "s0 s1 s2"},
    63: {12: "s0 s1", 13: "s2 s3", 14: "s3 s3"},
    64: {12: "s0 s1", 13: "s2 s3"},
    65: {13: "s1 s2", 14: "s2 s3"},
    66: {12: "fit0 s1"},
    67: {11: "s0 s1", 15: "fit2 fit2"},
}


@lru_cache(None)
def plan(n):
    result = []
    for i, part, _ in cuts(n):
        action = REVEALS[n].get(i)
        result.append((i, action.split()[part] if action else ACT[n].split()[i]))
    return result


def turning_point(p):
    from graphs import axes
    d = readings(58)
    j = int(np.argmin(abs(d["x"]-1.5)))
    ref, est = d["ref"][j], d["y"][1,j]
    txt(p,490,68,"방향 전환  /  실험 시각 1.50초",44)
    txt(p,130,154,"위치 (mm)",31,M,"b","l")
    xy = axes(p,130,205,765,420,[1,2,0,20])
    for series, color in [(d["ref"], INK), (d["y"][1],TEAL)]:
        path(p,[xy(t,v) for t,v in zip(d["x"],series) if 1<=t<=2],color,7)
        circle(p,*xy(1.5,series[j]),12,color)
    line(p,xy(1.5,ref),xy(1.5,est),"#C84C21",6)
    txt(p,490,718,"시간 (초)",31,M)
    txt(p,255,811,f"기준  {ref:.2f} mm",40)
    txt(p,724,811,f"등속 가정  {est:.2f} mm",40,TEAL)
    txt(p,490,911,f"순간 오차  {est-ref:+.2f} mm",46,"#C84C21")
    return p


@lru_cache(48)
def tile(n, idx):
    m = meta(n)
    p = Image.new("RGB", (1080, 1920), BG)
    cues = read(n, "timeline.json")
    q = cues[idx]
    s = q["scene"]
    txt(p, 54, 78, m["en"].upper(), 34, TEAL, "mb", "l", 819)
    txt(p, 1024, 78, f"0{s + 1}  /  06", 30, M, "mono", "r")
    line(p, (56, 125), (1024, 125), INK, 3)
    stamp(p, 56, 157, chr(65 + s), TEAL, 35)
    txt(p, 154, 188, PARTS[s], 28, M, "mb", "l")
    txt(p, 55, 282, q["title"], 63, INK, "b", "l", 964)
    line(p, (56, 1328), (1024, 1328), L, 2)
    box(p, 0, 1460, 1080, 460, D)
    txt(p, 56, 1523, f"AI CONCEPTS     /     {n}", 27, MINT, "mb", "l")
    t = int(q["start"])
    txt(p, 1022, 1523, f"{t // 60:02d}:{t % 60:02d}", 27, MINT, "mono", "r")
    for sz in range(49, 29, -1):
        lines = []
        for w in q["text"].split():
            if not lines or font(sz, "r").getlength(lines[-1] + " " + w) > 970:
                lines.append(w)
            else:
                lines[-1] += " " + w
        if len(lines) <= 2:
            break
    assert len(lines) <= 2
    for j, v in enumerate(lines):
        txt(p, 56, 1610 + j * 70, v, sz, PAPER, "r", "l", 971)
    line(p, (57, 1877), (1023, 1877), "#365565", 6)
    idx, a = plan(n)[idx]
    note = m["topic"]
    if a == "turn":
        note = "추정 위치 − 기준 위치  /  한 시점"
    elif idx < 6:
        note = DETAIL[n][idx]
    elif a[0] == "m":
        note = m["topic"] + "    /    계산 원리"
    elif a.startswith(("fit", "learn")):
        note = ("학습 중 저장한 예측" if a.startswith("learn") else "합성 실험") + "    /    " + m["names"][int(a[-1])]
    elif a in ("intro", "end"):
        note = "합성 실험    /    " + m["rig"]
    elif a in ("s0", "s1", "s2", "s3", "raw"):
        note = "같은 기록에서 세 조건을 비교"
    elif a == "extra":
        note = "2,000 rpm 초과 구간만 평가"
    elif a == "trees":
        note = "연한 선은 나무 10개    /    보라색은 100개 평균"
    elif a == "truth":
        note = "채점용 이름표    /    세 가지 운전 조건"
    txt(p, 540, 1393, note, 36, TEAL, "b", "m", 964)
    return p


def scene(n, i, u):
    i, a = plan(n)[i]
    m = meta(n)
    p = blank()
    if a == "turn":
        return turning_point(p)
    if a in ("intro", "end"):
        # Compare the same input and reference on the first and last frame.
        case = {60:0, 63:0, 64:2, 65:0, 66:0}.get(n,-1)
        return panel(n, case, 1., "overview" if n==64 and a=="intro" else "main")
    if a == "setup":
        v = ["intro", "setup", "end"].index(a)
        mid = shot(n, u, 958, 600, 2, v)
        middle(p, mid, 490, 334)
        caption(p, m["rig"] + "    /    관측 조건", 748, INK, 41)
        caption(p, m["xlabel"] + "     ×     " + m["ylabel"], 879, TEAL, 38)
        return p
    if a in ("source", "input", "truth"):
        return panel(n, -1, round(u, 2), "truth" if a == "truth" else "main")
    if a.startswith(("fit", "learn")):
        return panel(
            n, int(a[-1]), round(u, 2), "learn" if a.startswith("learn") else "main"
        )
    if a == "trees":
        return panel(n, 2, round(u, 2), "trees")
    if a == "config":
        caption(p, "세 신경망에서 맞춘 조건")
        for z, word in enumerate(["입력 9칸", "사용하지 않는 칸은 0", "같은 시작 가중치", "같은 학습 횟수"]):
            y = 216 + 186*z
            on = (z<2)==(u<.5)
            box(p,135,y-55,710,112,TEAL if on else L)
            caption(p,word,y,PAPER if on else INK,38)
        return p
    if a == "raw":
        caption(p, "오차를 비교하는 순서")
        words = [
            "기준과 예측의 차이",
            "차이를 각각 제곱",
            "모든 비교 위치에서 평균",
            "제곱근을 구해 단위 복원",
        ]
        for z, word in enumerate(words):
            y = 216 + 186 * z
            on = z == min(3, int(4 * u))
            box(p, 135, y - 55, 710, 112, TEAL if on else L)
            caption(p, word, y, PAPER if on else INK, 38)
        return p
    if a in ("s0", "s1", "s2", "s3", "extra"):
        return score(
            p, n, u, int(a[-1]) if a[0] == "s" else 0 if a == "raw" else 3, a == "extra"
        )
    if a.startswith("m"):
        return mechanism(n, int(a[-1]), u)
    if a in ("flow", "chain"):
        return chain(p, n, u, -1)
    raise ValueError(a)


def frame(n, i, t, cues):
    q = cues[i]
    first = last = i
    while first and plan(n)[first-1] == plan(n)[i]:
        first -= 1
    while last+1 < len(cues) and plan(n)[last+1] == plan(n)[i]:
        last += 1
    u = ease((t-cues[first]["start"])/(cues[last]["end"]-cues[first]["start"]))
    p = tile(n, i).copy()
    p.paste(scene(n, i, u), (50, 342))
    line(p, (57, 1877), (57 + round(966 * t / cues[-1]["until"]), 1877), MINT, 6)
    return p


def poster(n):
    m = meta(n)
    out = SITE / m["slug"]
    out.mkdir(parents=True, exist_ok=True)
    p = Image.new("RGB", (1080, 1920), BG)
    txt(p, 60, 95, f"AI CONCEPTS     /     {n}", 34, TEAL, "mb", "l")
    line(p, (60, 157), (1020, 157), INK, 4)
    txt(p, 60, 294, m["topic"], 101, INK, "b", "l", 955)
    txt(p, 60, 432, m["en"], 56, TEAL, "en", "l", 953)
    middle(p, shot(n, 0.68, 1050, 750, 4), 540, 909)
    d = readings(n)
    x = d["x"]
    ref = d["ref"]
    if n in (62, 64, 67):
        for v, k in zip(x, ref):
            circle(
                p,
                72 + (v - x.min()) / (x.max() - x.min()) * 932,
                1490 - (k - ref.min()) / np.ptp(ref) * 145,
                4,
                TEAL,
            )
    else:
        for k, c in ((ref, INK), (d["y"][1], TEAL)):
            lo = min(ref.min(), d["y"][1].min())
            hi = max(ref.max(), d["y"][1].max())
            path(
                p,
                [
                    (72 + j * 932 / (len(x) - 1), 1490 - (v - lo) / (hi - lo) * 142)
                    for j, v in enumerate(k)
                ],
                c,
                6,
            )
    words = m["title"].split()
    cut = min(
        range(1, len(words)),
        key=lambda j: abs(len(" ".join(words[:j])) - len(" ".join(words[j:]))),
    )
    for j, s in enumerate([" ".join(words[:cut]), " ".join(words[cut:])]):
        txt(p, 60, 1642 + j * 120, s, 73, TEAL if j else INK, "b", "l", 956)
    p.save(out / "overview.preview.jpg", quality=95, subsampling=0)


def proof(n):
    cues = read(n, "timeline.json")
    img = Image.new("RGB", (6 * 180, math.ceil(len(cues)/6) * 320), L)
    for i, q in enumerate(cues):
        for f in [0.0, 1.0, 0.73]:
            p = frame(n, i, q["start"] * (1 - f) + q["end"] * f, cues)
        img.paste(p.resize((178, 317)), (180 * (i % 6), 320 * (i // 6)))
    img.save(WORK / f"proof{n}.jpg", quality=92)
    poster(n)
    print(n, "OK", flush=True)


def encode(n):
    start = time.monotonic()
    cues = read(n, "timeline.json")
    idx = 0
    out = SITE / meta(n)["slug"]
    out.mkdir(parents=True, exist_ok=True)
    temp = WORK / str(n)
    with av.open(str(temp / "silent.mp4"), "w") as movie:
        stream = movie.add_stream("libx264", rate=FR)
        stream.width, stream.height, stream.pix_fmt = 1080, 1920, "yuv420p"
        stream.options = {"crf": "18", "preset": "veryfast", "threads": "3", "g": "72"}
        for j in range(math.ceil(cues[-1]["until"] * FR)):
            sec = j / FR
            if sec >= cues[idx]["until"]:
                idx += 1
            p = frame(n, idx, sec, cues)
            for pkt in stream.encode(av.VideoFrame.from_image(p)):
                movie.mux(pkt)
        for pkt in stream.encode():
            movie.mux(pkt)
    af = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))[
        "audioFilter"
    ]
    subprocess.run(
        [
            get_ffmpeg_exe(),
            "-y",
            "-loglevel",
            "error",
            "-i",
            temp / "silent.mp4",
            "-i",
            temp / "voice.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            af + ",aresample=48000,asetpts=N/SR/TB",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-ar",
            "48000",
            "-metadata:s:a:0",
            "language=kor",
            "-movflags",
            "+faststart",
            out / "overview.mp4",
        ],
        check=True,
    )
    for f in ["ko.vtt", "script.txt"]:
        shutil.copyfile(temp / f, out / f)
    poster(n)
    print(
        n,
        j + 1,
        (out / "overview.mp4").stat().st_size,
        round(time.monotonic() - start, 2),
        flush=True,
    )


if __name__ == "__main__":
    fun = proof if sys.argv[1] == "proof" else encode
    ns = list(map(int, sys.argv[2:])) or list(range(58, 68))
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(fun, ns))
