"""Render the single main feature from measured narration cues."""

import math
from graphics import (
    BG,
    CUES,
    D,
    DURATION,
    FPS,
    HERE,
    INK,
    Image,
    L,
    M,
    MINT,
    OUT,
    PAPER,
    PROFILE,
    TEAL,
    WORK,
    box,
    ease,
    font,
    line,
    lru_cache,
    txt,
)
from scenes import model, scene
from concurrent.futures import ProcessPoolExecutor
from imageio_ffmpeg import get_ffmpeg_exe
import av, shutil, subprocess, sys, time

SECTIONS = [
    v.split("|")[1]
    for v in (HERE / "story.txt").read_text("utf8").splitlines()
    if "|" in v
]
NOTES = [
    [
        "사고 실험    /    실제 생성 결과와 구분",
        "처음 질문    /    단어와 개념",
        "다른 표현    /    페달 · 체인 · 뒷바퀴",
        "검사 1    /    새 표현에서도 억제되는가",
        "검사 2    /    닮은 물체는 유지되는가",
    ],
    [
        "UnWSP    /    두 가지 편집 위치",
        "토큰과 수치의 관계를 나타낸 모식도",
        "색 블록은 문맥 벡터의 모식도",
        "잠재 확산    /    텍스트 조건 반복 참조",
    ],
    [
        "가상 자전거    /    휠베이스 1,050 mm",
        "설명용 예    /    Q와 K로 참조 비율 결정",
        "설명용 예    /    두 토큰의 가중합",
        "현재 블록의 입력과 Q, K 고정",
        "후속 블록에서는 재계산",
    ],
    [
        "독립적으로 탐색한 두 후보",
        "후보 A    /    선택한 두 행을 0으로",
        "후보 A    /    다른 행은 그대로",
        "후보 B    /    밸류 투영 행렬 편집",
    ],
    [
        "설계한 좌표    /    단위 없음",
        "가로는 공유, 세로는 목표 성분으로 가정",
        "원본    /    항등행렬",
        "대조 조건    /    대각선 방향을 약화",
        "보존 실패    /    가로 1 → 0.625",
    ],
    [
        "공유 성분을 뺀 잔차만 사용",
        "세로 방향을 75% 약화",
        "같은 강도 0.75    /    가로 성분 비교",
        "이름 없는 묘사    /    세로 0.8 → 0.2",
    ],
    [
        "가정 점검    /    보호한 벡터는 (1, 0)",
        "다른 문맥    /    오토바이의 입력 변경",
        "보존 실패    /    세로 0.4 → 0.1",
        "국소 계산    /    이미지 보존은 별도 검증",
    ],
    [
        "연구 방법    /    역할 분리",
        "편집 코드 실행    /    역전파 없음",
        "탐색 중 관찰    /    최종 시험과 구분",
        "분기 예시    /    원본에서 다른 위치 편집",
        "요청 횟수와 생성 이미지 수는 다름",
    ],
    [
        "계산 예    /    논문 측정값과 구분",
        "EMMA    /    물체 전체 · 0~100점",
        "EMMA    /    같은 표의 다른 방법과 비교",
        "EMMA    /    같은 모델 · 다른 표현",
        "화풍    /    조화평균은 높게, FID는 낮게",
    ],
    [
        "검증 설계    /    조건을 바꿔 다시 묻기",
        "탐색에서 보류한 표현으로 검사",
        "억제 · 보존 · 품질을 따로 기록",
        "UnWSP    /    행동으로 검증하는 가중치 편집",
    ],
]


@lru_cache(4)
def page(i):
    q = CUES[i]
    s, k = q["scene"], q["index"]
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 56, 77, "AI CONCEPTS     /     UnWSP", 34, TEAL, "mb", "l")
    txt(im, 1024, 77, f"{s + 1:02}   /   10", 33, M, "mb", "r")
    line(im, (56, 129), (1024, 129), INK, 4)
    txt(im, 57, 191, SECTIONS[s], 35, TEAL, "b", "l")
    txt(
        im,
        1024,
        191,
        [
            "가상 장면",
            "원리 도식",
            "설명용 예시",
            "탐색 후보",
            "2차원 모형",
            "2차원 모형",
            "2차원 모형",
            "논문 3·4절",
            "SD v1.4 · EMMA" if k else "설명용 예시",
            "적용 제안",
        ][s],
        32,
        M,
        "b",
        "r",
    )
    txt(im, 54, 285, q["title"], 68, INK, "b", "l", 970)
    line(im, (56, 1351), (1024, 1351), L, 3)
    txt(im, 540, 1411, NOTES[s][k], 39, TEAL, "b", "m", 961)
    box(im, 0, 1475, 1080, 445, D)
    for sz in range(49, 40, -1):
        lines = []
        for w in q["text"].split():
            if not lines or font(sz, "r").getlength(lines[-1] + " " + w) > 955:
                lines.append(w)
            else:
                lines[-1] += " " + w
        if len(lines) <= 3:
            break
    assert len(lines) <= 4
    for j, v in enumerate(lines):
        txt(im, 57, 1634 + 70 * (j - (len(lines) - 1) / 2), v, sz, PAPER, "r", "l", 967)
    line(im, (57, 1828), (1022, 1828), "#385465", 7)
    return im


def frame(i, sec):
    q = CUES[i]
    u = ease((sec - q["start"]) / (q["end"] - q["start"]))
    im = page(i).copy()
    im.paste(scene(q["scene"], q["index"], u), (50, 348))
    line(im, (57, 1828), (57 + round(965 * sec / DURATION), 1828), MINT, 7)
    t = int(sec)
    txt(
        im,
        57,
        1881,
        f"{t // 60:02}:{t % 60:02}   /   {int(DURATION // 60):02}:{int(DURATION % 60):02}",
        27,
        MINT,
        "mb",
        "l",
    )
    txt(im, 1024, 1881, "WEIGHT-SPACE PROGRAMMING", 25, MINT, "mb", "r")
    return im


def poster():
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 64, 99, "AI CONCEPTS     /     DIFFUSION", 36, TEAL, "mb", "l")
    line(im, (64, 171), (1016, 171), INK, 4)
    txt(im, 52, 341, "UnWSP", 157, INK, "en", "l")
    txt(im, 66, 502, "가중치 편집과 개념 제거", 52, TEAL, "b", "l")
    model(im, 540, 965, 1070, az=21)
    box(im, 0, 1395, 1080, 525, D)
    txt(im, 64, 1500, "WEIGHT-SPACE PROGRAMMING", 36, MINT, "mb", "l")
    txt(im, 64, 1638, "모델이 자전거를", 82, PAPER, "b", "l")
    txt(im, 64, 1760, "정말 잊었을까?", 82, MINT, "b", "l")
    im.save(OUT / "overview.preview.jpg", quality=94, subsampling=0)
    im.resize((405, 720)).save(WORK / "poster.jpg", quality=94)


def proof():
    for s in range(10):
        ids = [i for i, q in enumerate(CUES) if q["scene"] == s]
        sheet = Image.new("RGB", (280 * len(ids), 498), L)
        for j, i in enumerate(ids):
            q = CUES[i]
            sheet.paste(
                frame(i, q["start"] * 0.25 + q["end"] * 0.75).resize(
                    (278, 495), Image.Resampling.LANCZOS
                ),
                (280 * j, 0),
            )
        sheet.save(WORK / f"proof{s}.jpg", quality=95)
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
        stream.options = {"crf": "20", "preset": "veryfast", "threads": "4", "g": "72"}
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
            PROFILE["bitrate"],
            "-metadata:s:a:0",
            "language=kor",
            "-movflags",
            "+faststart",
            WORK / "master.mp4",
        ],
        check=True,
    )
    subprocess.run(
        [
            ff,
            "-y",
            "-v",
            "error",
            "-i",
            WORK / "master.mp4",
            "-threads",
            "6",
            "-preset",
            "medium",
            "-crf",
            "23",
            "-g",
            "288",
            "-keyint_min",
            "24",
            "-sc_threshold",
            "30",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-c:a",
            "copy",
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
