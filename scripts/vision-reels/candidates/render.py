"""Render the published visual treatment for each short example."""

import argparse
import json
import math
import subprocess
import sys
import tempfile
from functools import cache
from pathlib import Path

import av
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

STUDIO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO))
from voice import PROFILE, preview_clip, preview_lines
FPS = 15
# Bars within a topic always use one common scale. Labels carry the unit.
DATA = {
    "conv-filter-pair": ("특징값 · 107행 150열", ["같은 칸"], [[-5.69], [9.25]]),
    "batchnorm-fold": ("같은 위치의 출력", ["특징값"], [[-1.09611], [-1.09611]]),
    "unet-skip-detail": ("구별할 수 있는 입력 무늬", ["서로 다른 상태"], [[1], [2]]),
    "int8-channel-scale": ("가중치 0.04의 복원값", ["복원값"], [[0], [0.03969]]),
    "activation-range-tail": (
        "캘리브레이션 오차",
        ["작은 값 MAE", "꼬리 절대오차"],
        [[0.0098, 0.00392], [0.00098, 6]],
    ),
    "qat-rounding-step": (
        "한 번의 가중치 갱신",
        ["실수 가중치", "양자화 출력"],
        [[0.36, 0.25], [0.46, 0.50]],
    ),
    "distill-temperature": (
        "세 클래스의 확률 (%)",
        ["클래스 1", "클래스 2", "클래스 3"],
        [[86.7, 11.7, 1.6], [50.6, 30.7, 18.6]],
    ),
    "triplet-margin": (
        "마진 0.5에서의 비교",
        ["음성 제곱거리", "트리플릿 손실"],
        [[2, 0], [0.8, 0.1]],
    ),
    "ivf-probes": ("탐색량과 검색 결과", ["후보 수", "반환 좌표"], [[2, 3], [5, 5.1]]),
    "match-threshold": ("상품 8쌍에서의 오류 수", ["오수락", "누락"], [[2, 1], [1, 2]]),
    "yolox-head-decode": (
        "동일 격자의 검출 결과",
        ["왼쪽 x (px)", "신뢰 점수"],
        [[26, 0.4], [30, 0.6]],
    ),
    "detr-global-matching": (
        "각 정답에 배정한 비용",
        ["첫째 정답", "둘째 정답", "합계"],
        [[1, 7, 8], [2, 2, 4]],
    ),
    "bytetrack-low-score": ("이전 트랙과 연결된 검출", ["연결 수"], [[0], [1]]),
    "panoptic-pixel-ids": ("맞닿은 컵 여섯 픽셀", ["구별된 영역"], [[1], [2]]),
    "diou-ciou-shape": (
        "같은 IoU에서 비교",
        ["IoU", "DIoU", "CIoU"],
        [[0.36, 0.32, 0.32], [0.36, 0.36, 0.3557]],
    ),
    "monocular-scale": (
        "두 물체의 투영",
        ["너비 (m)", "거리 (m)", "영상 폭 (px)"],
        [[0.3, 3, 80], [0.6, 6, 80]],
    ),
    "flow-aperture": ("조건을 만족하는 속도", ["남은 후보"], [[2], [1]]),
    "nerf-density-step": (
        "마지막 색의 기여도",
        ["빨강", "파랑"],
        [[0.5, 0.5], [0.5, 0.5]],
    ),
    "resnet-backward-path": (
        "입력에 전달된 미분",
        ["블록 하나", "블록 둘"],
        [[0.2, 0.04], [1.2, 1.44]],
    ),
    "lora-merge-matrix": (
        "같은 입력의 출력 벡터",
        ["첫째 성분", "둘째 성분"],
        [[5, 2], [5, 2]],
    ),
    "dino-multicrop-teacher": (
        "학생과 교사의 뷰",
        ["학생 뷰", "감독 쌍"],
        [[2, 2], [4, 6]],
    ),
    "sae-sparse-code": (
        "같은 재구성의 비용",
        ["제곱 오차", "L1", "손실"],
        [[0, 2, 0.2], [0, 1.414, 0.1414]],
    ),
}
BG, FG, DIM = "#12242a", "#f1f5ed", "#b0c3c0"
COLORS = ("#84dfc4", "#ffc37f")


@cache
def font(size):
    return ImageFont.truetype("malgunbd.ttf", size)


def paragraph(d, xy, text, size, width, color=FG):
    x, y = xy
    line = ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if line and d.textlength(candidate, font=font(size)) > width:
            d.text((x, y), line, font=font(size), fill=color)
            y += size + 9
            line = word
        else:
            line = candidate
    d.text((x, y), line, font=font(size), fill=color)
    return y + size + 9


def slide(spec, variant, stage):
    title, labels, values = DATA[spec["id"]]
    opts = spec["comparison"]["options"]
    image = Image.new("RGB", (540, 960), BG)
    d = ImageDraw.Draw(image)
    paragraph(d, (32, 42), spec["label"], 21, 475, COLORS[0])
    paragraph(d, (32, 105), spec["title"], 34, 475)
    paragraph(d, (32, 252), title, 22, 475, DIM)
    visible = (0, 1) if variant == "compare" else (stage,)
    for pos, k in enumerate(visible):
        y = 315 + 165 * pos if variant == "compare" else 350
        paragraph(d, (32, y), opts[k][0], 22, 478, COLORS[k])
        for j, value in enumerate(values[k]):
            yy = y + 50 + j * (32 if variant == "compare" else 70)
            paragraph(d, (32, yy - 6), labels[j], 16, 150, DIM)
            scale = max(abs(values[a][j]) for a in (0, 1)) or 1
            signed = min(values[a][j] for a in (0, 1)) < 0
            origin = 279 if signed else 170
            bar = round((100 if signed else 215) * value / scale)
            d.line((170, yy + 9, 388, yy + 9), fill="#345056", width=3)
            d.line((origin, yy + 9, origin + bar, yy + 9), fill=COLORS[k], width=9)
            d.text((503, yy + 8), f"{value:g}", font=font(19), fill=FG, anchor="rm")
    if variant == "step" and spec["id"] == "conv-filter-pair":
        with Image.open(STUDIO / f"prep-34-43/filter-{stage}.png") as source:
            image.paste(source.convert("RGB").resize((352, 176)), (94, 475))
    if variant == "step" and spec["id"] in ("panoptic-pixel-ids", "unet-skip-detail"):
        if spec["id"] == "panoptic-pixel-ids":
            masks = [
                [[0, 0, 0, 0, 0], [0, 1, 1, 2, 0], [0, 1, 2, 2, 0], [0, 0, 0, 0, 0]]
            ]
        elif stage == 0:
            masks = [[[1, 0], [1, 0]]] * 2
        else:
            masks = [
                [[int(x == col) for x in range(4)] for _ in range(4)] for col in (0, 1)
            ]
        for n, mask in enumerate(masks):
            for y, row in enumerate(mask):
                for x, value in enumerate(row):
                    left = (182 if len(masks) == 1 else 95 + n * 195) + x * 32
                    top = 500 + y * 32
                    color = (
                        COLORS[1]
                        if stage and value == 2
                        else COLORS[0]
                        if value
                        else "#345056"
                    )
                    d.rectangle((left, top, left + 29, top + 29), fill=color)
    d.line((32, 678, 508, 678), fill="#486062", width=1)
    paragraph(d, (32, 702), opts[stage][0], 18, 475, COLORS[stage])
    paragraph(d, (32, 748), opts[stage][1], 23, 474)
    return image


def soundtrack(episode, speech):
    clips = []
    rates = set()
    for stage, sentences in enumerate(preview_lines(episode)):
        path = preview_clip(speech, episode, stage, sentences)
        if not path.is_file():
            raise FileNotFoundError(f"Run voice.py --preview for {episode} before rendering.")
        samples, rate = sf.read(path, dtype="int16")
        if samples.ndim != 1 or not samples.any():
            raise ValueError(f"Expected a mono narration in {path}")
        clips.append(samples)
        rates.add(rate)
    if len(rates) != 1:
        raise ValueError(f"Inconsistent narration sample rates for {episode}")
    counts = [math.ceil((len(clip) / rate + 0.75) * FPS) for clip in clips]
    track = np.zeros(round(sum(counts) * rate / FPS), dtype=np.int16)
    for stage, clip in enumerate(clips):
        start = round((sum(counts[:stage]) / FPS + 0.20) * rate)
        track[start : start + len(clip)] = clip
    return track, rate, counts


def render(spec, variant, counts, silent):
    with av.open(str(silent), "w") as out:
        v = out.add_stream("libx264", rate=FPS)
        v.width, v.height, v.pix_fmt = 540, 960, "yuv420p"
        v.options = {"crf": "19", "preset": "veryfast", "threads": "3"}
        for k, count in enumerate(counts):
            base = slide(spec, variant, k)
            for i in range(count):
                frame = base.copy()
                ImageDraw.Draw(frame).rectangle(
                    (32, 925, 32 + int(476 * (i + 1) / count), 928), fill=COLORS[k]
                )
                for packet in v.encode(av.VideoFrame.from_image(frame)):
                    out.mux(packet)
        for packet in v.encode():
            out.mux(packet)


def render_example(spec, variant, media, speech, ffmpeg):
    track, rate, counts = soundtrack(spec["id"], speech)
    folder = media / spec["id"]
    folder.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        sf.write(work / "voice.wav", track, rate)
        render(spec, variant, counts, work / "silent.mp4")
        subprocess.run([
            ffmpeg, "-loglevel", "error", "-y", "-i", work / "silent.mp4",
            "-i", work / "voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-af", PROFILE["audioFilter"], "-ar", str(PROFILE["sampleRate"]),
            "-c:a", "aac", "-b:a", PROFILE["bitrate"], "-metadata:s:a:0",
            "language=kor", "-t", f"{sum(counts) / FPS:.9f}", "-movflags", "+faststart",
            work / f"{variant}.mp4",
        ], check=True)
        (work / f"{variant}.mp4").replace(folder / f"{variant}.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("media", type=Path)
    parser.add_argument("speech", type=Path)
    parser.add_argument("episodes", nargs="*")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    catalog = json.loads((STUDIO / "candidates/catalog.json").read_text("utf8"))
    selected = {Path(item["file"]).parent.name: Path(item["file"]).stem for item in catalog
                if item["file"].startswith("planned-candidates/")}
    for topic in args.episodes or DATA:
        if topic not in DATA:
            parser.error(f"Unknown preview episode: {topic}")
        spec = json.loads((STUDIO / f"{topic}.json").read_text("utf-8"))
        render_example(spec, selected[topic], args.media, args.speech, args.ffmpeg)
        print(topic, flush=True)
