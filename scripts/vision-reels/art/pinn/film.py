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
    REF,
    TEAL,
    WORK,
    D,
    L,
    M,
    box,
    ease,
    font,
    line,
    middle,
    rig,
    stamp,
    strip,
    txt,
)
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from scenes import scene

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
        "가상 실험 장치    /    센서 3개",
        "막대 길이 100 mm    /    온도 색상 표시",
        "온도 기록은 6초에서 끝납니다",
        "물리 정보 신경망    /    PINN",
    ],
    [
        "경계 조건    /    양 끝 20°C",
        "1차원 열전도    /    내부 열원 없음",
        "처음 온도 기록 9개",
        "위치 3곳에서 2초, 4초, 6초에 관측",
    ],
    [
        "입력    /    위치 x, 시간 t",
        "출력    /    온도 T",
        "같은 경계 조건을 적용",
        "6초까지의 관측값 18개로 학습",
    ],
    [
        "뜨거운 곳에서 주변으로 열이 이동",
        "가열 직후보다 온도가 높아진 지점",
        "들어오는 열이 더 많은 초기 구간",
        "온도 곡선이 휘는 방향에 주목",
    ],
    [
        "온도 기록이 없는 자리에서도 검사",
        "시간으로 한 번, 위치로 두 번 미분",
        "열확산율 80 mm²/s를 사용",
        "잔차는 두 변화율의 차이",
    ],
    [
        "무차원화한 값에 가중치를 적용",
        "미래 구간에는 방정식만 적용",
        "학습 중 저장한 6단계의 실제 출력",
        "초기 온도 기록이 필요한 이유",
    ],
    [
        "두 성분을 더해 구한 기준 온도",
        "위치 50 mm    /    시각 20초",
        "진한 선은 기준 온도    /    초기값 570",
        "같은 출발점에서 방정식만 추가",
    ],
    [
        "6.2초부터 20초까지 0.2초 간격",
        "같은 시험 격자에서 다섯 번 비교",
        "한 실행의 점수는 6,930곳의 평균",
        "이상적인 합성 실험에서의 결과",
    ],
    [
        "열확산율    80 → 40 mm²/s",
        "진한 선은 원래 물성의 기준 온도",
        "부정확한 물성이 예측에 준 영향",
        "실제 측정 장비의 정밀도와 구분",
    ],
    [
        "온도 예측과 물성 추정",
        "예시    /    가운데 온도 변화",
        "해석식이 있는 문제로 검증",
        "물리 정보 신경망    /    PINN",
    ],
]


@lru_cache(4)
def page(i):
    q = CUES[i]
    s = q["scene"]
    k = q["index"]
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 56, 76, "PHYSICS-INFORMED NEURAL NETWORKS", 33, TEAL, "mb", "l")
    txt(im, 1024, 76, f"{s + 1:02d}   /   10", 30, M, "mono", "r")
    line(im, (56, 120), (1024, 120), INK, 3)
    stamp(im, 57, 162, chr(65 + s), TEAL, 35)
    txt(im, 154, 192, HEAD[s], 28, M, "mb", "l")
    txt(im, 56, 283, q["title"], 65, INK, "b", "l", 962)
    line(im, (56, 1327), (1024, 1327), L, 2)
    txt(im, 540, 1390, notes[s][k], 38, TEAL, "b", "m", 965)
    box(im, 0, 1460, 1080, 460, D)
    txt(im, 57, 1523, "AI CONCEPTS     /     57", 26, MINT, "mb", "l")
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
    txt(im, 64, 95, "AI CONCEPTS      /      57", 33, TEAL, "mb", "l")
    line(im, (64, 159), (1016, 159), INK, 4)
    txt(im, 64, 290, "PINN", 151, INK, "en", "l")
    txt(im, 64, 452, "물리 정보 신경망", 80, TEAL, "b", "l")
    middle(im, rig(1054, 764, 30, 45, 141, 0.48, 0, 4), 540, 964)
    strip(im, 64, 1400, 951, 79, REF[0])
    txt(im, 64, 1632, "온도계가 꺼진 뒤에도", 65, INK, "b", "l")
    txt(im, 64, 1756, "온도를 예측할 수 있을까?", 65, TEAL, "b", "l")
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
