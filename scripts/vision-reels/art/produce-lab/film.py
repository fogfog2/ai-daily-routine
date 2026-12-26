"""Render at 24 fps using actual narration times. Fixed values never tween."""

import math, json, subprocess, shutil, sys
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import av
from imageio_ffmpeg import get_ffmpeg_exe
from graphics import *
from voice_track import script


@lru_cache(None)
def timeline(n):
    cues = json.loads((WORK / str(n) / "timeline.json").read_text("utf8"))
    assert [q["text"] for q in cues] == [
        b for part in script(n) for a, b in part["lines"]
    ]
    return cues


@lru_cache(30)
def base(n, i):
    q = timeline(n)[i]
    s, k = q["scene"], q["index"]
    p = Image.new("RGB", (1080, 1920), BG)
    head(p, n, s, q["title"])
    if s in (0, 5):
        contrast(p, n, 3 if n == 75 and s == 5 else TOPICS[n]["failure"])
    elif s == 3:
        bars(p, n, k)
    elif s == 4:
        inspect(p, n, k)
    else:
        mechanism(p, n, s, k, 0.5)
    line(p, (60, 1470), (1020, 1470), RULE, 3)
    left(p, 60, 1538, TOPICS[n]["topic"], 34, MINT)
    right(p, 1020, 1538, "사진 1장  /  직접 계산", 32, MUTE)
    for size in range(52, 36, -1):
        lines = []
        for word in q["text"].split():
            if lines and font(size, "r").getlength(lines[-1] + " " + word) <= 949:
                lines[-1] += " " + word
            else:
                lines.append(word)
        if len(lines) <= 2:
            break
    assert len(lines) <= 2, lines
    for j, z in enumerate(lines):
        txt(p, 57, 1648 + 82 * j, z, size, INK, "r", "l", 964)
    left(p, 60, 1841, SOURCE, 26, MUTE)
    right(p, 1020, 1841, f"{i + 1:02d}   /   {len(timeline(n))}", 29, MUTE)
    box(p, 60, 1881, 960, 5, RULE)
    return p


def frame(n, i, t):
    p = base(n, i).copy()
    cues = timeline(n)
    q = cues[i]
    s, k = q["scene"], q["index"]
    u = ease((t - q["start"]) / (q["end"] - q["start"]))
    if s in (0, 5):
        # Move the emphasis from the known center to the actual detection.
        j = 3 if s == 5 and n == 75 else TOPICS[n]["failure"]
        a = annotated_focus(n, j, k if s == 0 else 1)
        circle(p, *a, 47 + round(6 * sin(2 * pi * u)), None, INK, 3)
    if s == 1 and n in (72, 75) or s == 2 and n == 75:
        p.paste(animated(n, s, k, round(u * 64)), (0, 370))
    if s == 2 and n in (71, 72):
        # Probe actual score-map coordinates without changing its data.
        if n == 71:
            x, y = ROWS[71][3]["output"][0]
            x = round(30 + (x - 30) * u)
            v = Z_cached("corr45")[y - 30, x - 30]
            for xx, yy in [
                (60 + (x + 0.5) * 462 / 480, 495 + (y + 0.5) * 462 / 480),
                (555 + (x - 30 + 0.5) * 462 / 420, 495 + (y - 30 + 0.5) * 462 / 420),
            ]:
                circle(p, xx, yy, 11, GOLD, BG, 3)
            mid(p, 1300, f"탐색 위치 ({x}, {y})    /    상관 {v:.3f}", 32, GOLD)
        else:
            x, y = Z_cached("picks0")[min(31, int(u * 32))]
            for xx in (60, 555):
                circle(p, xx + x * 462 / 480, 495 + y * 462 / 480, 14, None, GOLD, 4)
    if s == 2 and n == 73:
        x = 63 + 15 * round(63 * u)
        for j in range(3):
            box(p, x, 473 + j * 246, 12, 141, None, GOLD, 3)
    if s == 2 and n == 74:
        r = ROWS[n][3]
        for ix in (0, 1):
            a, b = r["points"][ix], r["output"][ix]
            x, y = 60 + a[0] * 462 / 480, 490 + a[1] * 462 / 480
            v, w = 555 + b[0] * 462 / 480, 490 + b[1] * 462 / 480
            circle(p, x + (v - x) * u, y + (w - y) * u, 11, INK, BG, 3)
    box(p, 60, 1881, round(960 * t / cues[-1]["until"]), 5, MINT)
    return p


@lru_cache(None)
def Z_cached(key):
    return Z[key]


@lru_cache(4)
def animated(n, s, k, tick):
    p = Image.new("RGB", (1080, 1460), BG)
    mechanism(p, n, s, k, tick / 64)
    return p.crop((0, 370, 1080, 1458))


def annotated_focus(n, j, k):
    i = TOPICS[n]["idx"]
    a, b = [np.array(ROWS[n][j][key][i]) for key in ("target", "output")]
    size = {71: 480, 72: 130, 73: 300, 74: 100, 75: 150}[n]
    origin = np.array(ROWS[n][0]["output"][i]) if n == 75 else b
    start = np.clip(np.round((a + origin) * 0.5 - size / 2), 0, 480 - size)
    return tuple(
        np.round(((a if k == 0 else b) - start + 0.5) * 870 / size - 0.5 + [105, 452])
        .astype(int)
        .tolist()
    )


def proof(n):
    cues = timeline(n)
    im = Image.new("RGB", (7 * 216, 3 * 384))
    for i, q in enumerate(cues):
        pic = frame(n, i, (q["start"] + q["end"]) / 2)
        im.paste(pic.resize((216, 384)), (i % 7 * 216, i // 7 * 384))
    im.save(WORK / f"proof{n}.jpg", quality=90)
    out = SITE / TOPICS[n]["slug"]
    out.mkdir(parents=True, exist_ok=True)
    cover = base(n, 0).copy()
    box(cover, 0, 1475, 1080, 445, BG)
    left(cover, 60, 1590, TOPICS[n]["topic"], 58, MINT)
    left(cover, 60, 1710, TOPICS[n]["title"], 48, INK)
    left(cover, 60, 1841, SOURCE, 30, MUTE)
    cover.save(out / "overview.preview.jpg", quality=94, subsampling=0)
    print(n, "proof", flush=True)


def render(n):
    cues = timeline(n)
    out = SITE / TOPICS[n]["slug"]
    temp = WORK / str(n)
    i = 0
    with av.open(str(temp / "silent.mp4"), "w") as movie:
        stream = movie.add_stream("libx264", rate=24)
        stream.width, stream.height, stream.pix_fmt = 1080, 1920, "yuv420p"
        stream.options = {"crf": "17", "preset": "veryfast", "threads": "3", "g": "48"}
        for j in range(math.ceil(cues[-1]["until"] * 24)):
            t = j / 24
            if t >= cues[i]["until"]:
                i += 1
            picture = frame(n, i, t)
            for packet in stream.encode(av.VideoFrame.from_image(picture)):
                movie.mux(packet)
        for packet in stream.encode():
            movie.mux(packet)
    af = json.loads((HERE.parents[1] / "narration-profile.json").read_text("utf8"))[
        "audioFilter"
    ]
    subprocess.run(
        [
            get_ffmpeg_exe(),
            "-v",
            "error",
            "-y",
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
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "144k",
            "-metadata:s:a:0",
            "language=kor",
            "-movflags",
            "+faststart",
            out / "overview.mp4",
        ],
        check=True,
    )
    for f in ("script.txt", "ko.vtt"):
        shutil.copyfile(temp / f, out / f)
    print(n, j + 1, "frames", flush=True)


if __name__ == "__main__":
    ns = list(map(int, sys.argv[2:])) or list(TOPICS)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(proof if sys.argv[1] == "proof" else render, ns))
