"""Render the single main feature from measured narration cues."""

import math
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import av
from graphics import (
    BG,
    CUES,
    DURATION,
    FPS,
    HERE,
    INK,
    MINT,
    OUT,
    PAPER,
    PROFILE,
    TEAL,
    TOPIC,
    WORK,
    D,
    Image,
    L,
    M,
    N,
    box,
    ease,
    font,
    line,
    lru_cache,
    txt,
)
from imageio_ffmpeg import get_ffmpeg_exe
from scenes import NOTES, poster, scene

SECTIONS = [
    v.split("|")[1]
    for v in (HERE / f"{N}.txt").read_text("utf8").splitlines()
    if "|" in v
]


@lru_cache(4)
def page(i):
    q = CUES[i]
    s, k = q["scene"], q["index"]
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 56, 77, f"AI CONCEPTS    /    {N}", 34, TEAL, "mb", "l")
    txt(im, 1024, 77, f"{s + 1:02}   /   07", 33, M, "mb", "r")
    line(im, (56, 129), (1024, 129), INK, 4)
    txt(im, 57, 191, SECTIONS[s] if s else "열 센서판 실험", 35, TEAL, "b", "l")
    txt(im, 1024, 191, "합성 실험   ·   " + TOPIC["topic"], 32, M, "b", "r")
    txt(im, 54, 285, q["title"], 68, INK, "b", "l", 970)
    line(im, (56, 1351), (1024, 1351), L, 3)
    txt(im, 540, 1411, NOTES[s][k], 39, TEAL, "b", "m", 961)
    box(im, 0, 1475, 1080, 445, D)
    for sz in range(49, 32, -1):
        lines = []
        for w in q["text"].split():
            if not lines or font(sz, "r").getlength(lines[-1] + " " + w) > 955:
                lines.append(w)
            else:
                lines[-1] += " " + w
        if len(lines) <= 2:
            break
    assert len(lines) <= 2
    for j, v in enumerate(lines):
        txt(im, 57, 1634 + 70 * (j - (len(lines) - 1) / 2), v, sz, PAPER, "r", "l", 967)
    line(im, (57, 1828), (1022, 1828), "#385465", 7)
    return im


def frame(i, sec):
    q = CUES[i]
    u = ease((sec - q["start"]) / (q["end"] - q["start"]))
    im = page(i).copy()
    im.paste(scene(q["scene"], q["index"], u, sec), (50, 348))
    line(im, (57, 1828), (57 + round(965 * sec / DURATION), 1828), MINT, 7)
    t = int(sec)
    txt(
        im,
        57,
        1881,
        f"{t // 60:02}:{t % 60:02}   /   {round(DURATION) // 60:02}:{round(DURATION) % 60:02}",
        27,
        MINT,
        "mb",
        "l",
    )
    txt(im, 1024, 1881, TOPIC["tag"], 25, MINT, "mb", "r")
    return im


def proof():
    for s in range(7):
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
        stream.options = {"crf": "21", "preset": "veryfast", "threads": "4", "g": "72"}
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
        for s in range(7):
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
    shutil.copyfile(WORK / "master.mp4", OUT / "overview.mp4")
    for f in ["ko.vtt", "script.txt"]:
        shutil.copyfile(WORK / f, OUT / f)
    poster()


if __name__ == "__main__":
    if sys.argv[1] == "proof":
        proof()
    elif sys.argv[1] == "finish":
        finish()
    else:
        ns = [int(v) for v in sys.argv[2:]] or list(range(7))
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(render, ns))
        if len(ns) == 7:
            finish()
