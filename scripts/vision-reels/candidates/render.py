"""Render two reviewable Korean shorts from each of the 34–55 storyboards."""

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
    try:
        return ImageFont.truetype("malgunbd.ttf", size)
    except OSError:
        return ImageFont.truetype("NotoSansCJK-Bold.ttc", size, index=1)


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


def editorial_slide(episode, stage):
    image = Image.new("RGB", (540, 960), BG)
    draw = ImageDraw.Draw(image)
    summary = stage == 2
    if episode == "match-threshold":
        paragraph(draw, (32, 45), "유사도 임계값", 22, 475, COLORS[0])
        paragraph(draw, (32, 108), "기준을 올리면 오류가 줄까?", 34, 475)
        paragraph(draw, (32, 228), "같은 상품 4쌍 · 다른 상품 4쌍", 22, 475, DIM)
        for index, (threshold, counts) in enumerate([("0.70", (2, 1)), ("0.80", (1, 2))]):
            top = 302 + 183 * index
            color = COLORS[index] if summary or index == stage else DIM
            draw.text((32, top), f"기준 {threshold}", font=font(26), fill=color)
            for row, (name, count) in enumerate(zip(("오수락", "누락"), counts)):
                y = top + 64 + row * 43
                draw.text((33, y), name, font=font(20), fill=FG, anchor="lm")
                for n in range(4):
                    left = 155 + n * 45
                    draw.rounded_rectangle((left, y-8, left+36, y+8), radius=3,
                                           fill=color if n < count else "#345056")
                draw.text((475, y), f"{count} / 4", font=font(22), fill=color, anchor="rm")
        text = ("이 예시에서는 오류가 총 3건으로 같습니다." if summary else
                "다른 상품을 같은 것으로 받아들이면 오수락입니다." if stage == 0 else
                "같은 상품을 놓치면 누락입니다.")
        if summary:
            paragraph(draw, (32, 700), "오수락 2→1 · 누락 1→2", 28, 475, COLORS[1])
        paragraph(draw, (32, 770), text, 24, 475)
    else:
        paragraph(draw, (32, 45), "잔차 블록의 역전파", 22, 475, COLORS[0])
        paragraph(draw, (32, 108), "기울기는 어디에서 더해질까?", 34, 475)
        paragraph(draw, (32, 226), "스칼라 예시 · 열린 ReLU · 상류 기울기 1", 20, 475, DIM)
        if summary:
            for i, row in enumerate([("경로", "블록 1개", "블록 2개"),
                                     ("변환만", "0.2", "0.04"), ("항등 + 변환", "1.2", "1.44")]):
                y = 340 + i * 90
                for x, value in zip((32, 241, 387), row):
                    draw.text((x, y), value, font=font(22), fill=DIM if i == 0 else FG)
                draw.line((32, y+55, 508, y+55), fill="#486062", width=2)
            paragraph(draw, (32, 708), "블록 안에서는 더하고, 블록 사이에서는 곱합니다.", 27, 475)
        else:
            draw.text((32, 315), "입력 쪽", font=font(22), fill=DIM)
            draw.text((420, 315), "출력 쪽", font=font(22), fill=DIM)
            draw.line([(455, 470), (407, 470), (407, 409), (120, 409), (120, 470), (68, 470)], fill=COLORS[1], width=5)
            draw.polygon([(63, 470), (80, 460), (80, 480)], fill=FG)
            draw.text((178, 361), "변환 경로 × 0.2", font=font(23), fill=COLORS[1])
            if stage:
                draw.line([(407, 470), (407, 546), (120, 546), (120, 470)], fill=COLORS[0], width=5)
                draw.text((175, 562), "항등 경로 × 1", font=font(23), fill=COLORS[0])
                draw.ellipse((103, 453, 137, 487), fill=BG, outline=FG, width=2)
                draw.text((120, 469), "+", font=font(23), fill=FG, anchor="mm")
            equation = "1 + 0.2 = 1.2" if stage else "0.2 × 0.2 = 0.04"
            paragraph(draw, (32, 707), equation, 34, 475, COLORS[stage])
            text = "두 경로가 입력에서 합쳐집니다." if stage else "같은 블록 두 개를 지난 기울기입니다."
            paragraph(draw, (32, 785), text, 24, 475)
    return image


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
    edited = (spec["id"], variant) in {("match-threshold", "compare"), ("resnet-backward-path", "step")}
    with av.open(str(silent), "w") as out:
        v = out.add_stream("libx264", rate=FPS)
        v.width, v.height, v.pix_fmt = 540, 960, "yuv420p"
        v.options = {"crf": "19", "preset": "veryfast", "threads": "3"}
        for k, count in enumerate(counts):
            base = editorial_slide(spec["id"], k) if edited else slide(spec, variant, k)
            for i in range(count):
                frame = base.copy()
                ImageDraw.Draw(frame).rectangle(
                    (32, 925, 32 + int(476 * (i + 1) / count), 928), fill=COLORS[min(k, 1)]
                )
                for packet in v.encode(av.VideoFrame.from_image(frame)):
                    out.mux(packet)
        for packet in v.encode():
            out.mux(packet)


def render_pair(spec, media, speech, ffmpeg, suffix=""):
    track, rate, counts = soundtrack(spec["id"], speech)
    folder = media / spec["id"]
    folder.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        sf.write(work / "voice.wav", track, rate)
        for variant in ("compare", "step"):
            stages = list(counts)
            if (spec["id"], variant) in {("match-threshold", "compare"), ("resnet-backward-path", "step")}:
                stages.append(33 if spec["id"] == "match-threshold" else 48)
            render(spec, variant, stages, work / "silent.mp4")
            subprocess.run([
                ffmpeg, "-loglevel", "error", "-y", "-i", work / "silent.mp4",
                "-i", work / "voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", PROFILE["audioFilter"] + ",apad", "-ar", str(PROFILE["sampleRate"]),
                "-c:a", "aac", "-b:a", PROFILE["bitrate"], "-metadata:s:a:0",
                "language=kor", "-t", f"{sum(stages) / FPS:.9f}", "-movflags", "+faststart",
                work / f"{variant}.mp4",
            ], check=True)
        for variant in ("compare", "step"):
            stem = variant + suffix
            subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-i", work / f"{variant}.mp4",
                            "-frames:v", "1", "-q:v", "3", work / f"{stem}.preview.jpg"], check=True)
            (work / f"{variant}.mp4").replace(folder / f"{stem}.mp4")
            (work / f"{stem}.preview.jpg").replace(folder / f"{stem}.preview.jpg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("media", type=Path)
    parser.add_argument("speech", type=Path)
    parser.add_argument("episodes", nargs="*")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--suffix", choices=("", "-f2"), default="")
    args = parser.parse_args()
    for topic in args.episodes or DATA:
        if topic not in DATA:
            parser.error(f"Unknown preview episode: {topic}")
        spec = json.loads((STUDIO / f"{topic}.json").read_text("utf-8"))
        render_pair(spec, args.media, args.speech, args.ffmpeg, args.suffix)
        print(topic, flush=True)
