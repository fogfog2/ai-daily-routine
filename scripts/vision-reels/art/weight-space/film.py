"""Compose the single portrait master from measured cue lengths and procedural scenes."""

import json
import math
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import av
from base import (
    BG,
    HERE,
    INK,
    MINT,
    OUT,
    PAPER,
    TEAL,
    WORK,
    D,
    L,
    M,
    Z,
    box,
    ease,
    font,
    heat,
    line,
    middle,
    stamp,
    txt,
)
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from scenes import plate, scene

FPS = 24
CUES = json.loads((WORK / "timeline.json").read_text("utf8"))
HEAD = [
    line.split("|")[-1]
    for line in (HERE / "story.txt").read_text(encoding="utf8").splitlines()
    if "|" in line
]
DURATION = CUES[-1]["until"]
PROFILE = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))
notes = [
    [
        "가상 가공품    /    72 × 56 × 9 mm",
        "면적 고정    /    중심 구멍만 비교",
        "두 모델에서 꺼낸 뉴런별 계수",
    ],
    [
        "가중치와 편향을 한 점의 좌표로",
        "97차원 중 좌표 3개만 표시",
        "은닉 뉴런 24개와 출력 편향 1개",
        "가중치 사이의 관계를 학습",
    ],
    [
        "도면의 중심 영역을 관찰",
        "한 점에서 가장 가까운 테두리까지",
        "부호가 방향을 구분합니다",
        "좌표 (x, y)   →   신경망   →   거리 d",
    ],
    [
        "학습 전    /    모델 481",
        "설계 거리와 예측 거리의 제곱 오차",
        "학습 중 저장한 단계별 출력",
        "모델 481의 평균 절대 오차  0.156 mm",
    ],
    [
        "각 쌍은 같은 면적과 같은 중심",
        "모델마다 97개 매개변수",
        "학습 대상이 되는 모델들의 모음",
        "분류 입력은 가중치와 편향뿐",
    ],
    [
        "입력 2개   →   뉴런 24개   →   출력 1개",
        "같이 움직일 숫자 네 개",
        "입력과 출력을 함께 재배열",
        "비교용 개입    /    출력 연결만 재배열",
    ],
    [
        "순서에 따라 각 숫자의 위치가 달라짐",
        "24개 묶음에 같은 규칙 적용",
        "특징마다 24개 값의 평균을 계산",
        "원형과 긴 구멍의 두 종류로 분류",
    ],
    [
        "같은 쌍은 같은 분할에 배정",
        "같은 시험 세트에서 5회 비교",
        "이번 합성 실험의 평균 정답률",
        "시험 쌍 480 · 481    /    초기값 270",
    ],
    [
        "모델의 기능은 그대로 유지",
        "색칠한 면적은 판정 변경 비율",
        "순서 변경 전후의 판정 비교",
        "윤곽의 흰 점선은 설계 경계",
    ],
    [
        "이해와 표현    /    순열 대칭",
        "학습 모델 검색    /    코사인 유사도",
        "조건에서 가중치로    /    후속 연구",
        "다른 구조로의 일반화는 미검증",
        "처음의 두 모델을 올바르게 분류",
        "Weight Space Learning",
    ],
]


@lru_cache(4)
def page(i):
    q = CUES[i]
    s = q["scene"]
    k = q["index"]
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 56, 76, "WEIGHT SPACE LEARNING", 33, TEAL, "mb", "l")
    txt(im, 1024, 76, f"{s + 1:02d}   /   10", 30, M, "mono", "r")
    line(im, (56, 120), (1024, 120), INK, 3)
    stamp(im, 57, 162, chr(65 + s), TEAL, 35)
    txt(im, 154, 192, HEAD[s], 28, M, "mb", "l")
    txt(im, 56, 283, q["title"], 65, INK, "b", "l", 962)
    line(im, (56, 1327), (1024, 1327), L, 2)
    txt(im, 540, 1390, notes[s][k], 38, TEAL, "b", "m", 965)
    box(im, 0, 1460, 1080, 460, D)
    txt(im, 57, 1523, "AI CONCEPTS     /     56", 26, MINT, "mb", "l")
    t = int(q["start"])
    txt(im, 1022, 1523, f"{t // 60:02d}:{t % 60:02d}", 26, MINT, "mono", "r")
    for sz in range(49, 38, -1):
        lines = []
        for w in q["text"].split():
            if not lines or font(sz, "r").getlength(lines[-1] + " " + w) > 972:
                lines.append(w)
            else:
                lines[-1] += " " + w
        if len(lines) <= 4:
            break
    assert len(lines) <= 4, (i, lines)
    for j, v in enumerate(lines):
        txt(im, 57, 1611 + 70 * j, v, sz, PAPER, "r", "l", 971)
    line(im, (57, 1877), (1023, 1877), "#365565", 6)
    return im


def frame(i, sec):
    q = CUES[i]
    u = ease((sec - q["start"]) / (q["end"] - q["start"]))
    im = page(i).copy()
    im.paste(scene(q["scene"], q["index"], u), (50, 341))
    line(im, (57, 1877), (57 + round(966 * sec / DURATION), 1877), MINT, 6)
    return im


def poster():
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 64, 95, "AI CONCEPTS      /      56", 33, TEAL, "mb", "l")
    line(im, (64, 159), (1016, 159), INK, 4)
    txt(im, 64, 295, "Weight Space", 116, INK, "en", "l", 950)
    txt(im, 64, 434, "Learning", 116, INK, "en", "l")
    middle(im, plate(481, 1054, 858, 25, 42, 98, 4), 540, 978)
    heat(im, Z[481].T, 68, 1454, 944, 103)
    txt(im, 64, 1686, "가중치만 보고 구멍의", 67, INK, "b", "l")
    txt(im, 64, 1795, "모양을 알아낼 수 있을까?", 67, TEAL, "b", "l")
    im.save(OUT / "overview.preview.jpg", quality=96, subsampling=0)
    im.resize((405, 720)).save(WORK / "poster.jpg")


def proof():
    for start in range(0, len(CUES), 20):
        sheet = Image.new("RGB", (5 * 253, 4 * 450), "#b9c6c6")
        for j, q in enumerate(CUES[start : start + 20]):
            im = frame(start + j, q["start"] * 0.33 + q["end"] * 0.67)
            sheet.paste(
                im.resize((251, 446), Image.Resampling.LANCZOS),
                (j % 5 * 253, j // 5 * 450),
            )
        sheet.save(WORK / f"proof{start}.jpg", quality=94)
    poster()


def render(s):
    start = time.monotonic()
    ids = [i for i, q in enumerate(CUES) if q["scene"] == s]
    f0 = math.ceil((CUES[ids[0] - 1]["until"] if s else 0) * FPS)
    f1 = math.ceil(CUES[ids[-1]]["until"] * FPS)
    index = ids[0]
    with av.open(str(WORK / f"chapter{s}.mp4"), "w") as video:
        stream = video.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = 1080, 1920, "yuv420p"
        stream.options = {"crf": "17", "preset": "veryfast", "threads": "4", "g": "72"}
        for j in range(f0, f1):
            if j / FPS >= CUES[index]["until"]:
                index += 1
            im = frame(index, j / FPS)
            for pkt in stream.encode(av.VideoFrame.from_image(im)):
                video.mux(pkt)
        for pkt in stream.encode():
            video.mux(pkt)
    page.cache_clear()
    print(
        "Encoded chapter",
        s,
        f1 - f0,
        "frames in",
        round(time.monotonic() - start, 1),
        "s",
        flush=True,
    )


def finish():
    ff = get_ffmpeg_exe()
    # Uniform PTS for every frame, regardless of chapter duration rounding.
    with av.open(str(WORK / "silent.mp4"), "w") as output:
        stream = None
        count = 0
        for s in range(10):
            with av.open(str(WORK / f"chapter{s}.mp4")) as src:
                srcv = src.streams.video[0]
                if stream is None:
                    stream = output.add_stream_from_template(srcv)
                    stream.time_base = srcv.time_base
                offset = int(count / FPS / srcv.time_base + 0.5)
                for packet in src.demux(srcv):
                    if packet.dts is None:
                        continue
                    packet.pts += offset
                    packet.dts += offset
                    packet.stream = stream
                    output.mux(packet)
                    count += 1
    assert count == math.ceil(DURATION * FPS), count
    subprocess.run(
        [
            ff,
            "-y",
            "-loglevel",
            "error",
            "-i",
            WORK / "silent.mp4",
            "-i",
            WORK / "voice.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            PROFILE["audioFilter"] + ",aresample=48000,asetpts=N/SR/TB",
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-metadata:s:a:0",
            "language=kor",
            "-movflags",
            "+faststart",
            OUT / "overview.mp4",
        ],
        check=True,
    )
    for f in ["ko.vtt", "script.txt"]:
        shutil.copyfile(WORK / f, OUT / f)
    poster()


if __name__ == "__main__":
    if sys.argv[1] == "proof":
        proof()
    elif sys.argv[1] == "finish":
        finish()
    else:
        ns = [int(v) for v in sys.argv[2:]] or list(range(10))
        with ProcessPoolExecutor(2) as pool:
            list(pool.map(render, ns))
        if len(ns) == 10:
            finish()
