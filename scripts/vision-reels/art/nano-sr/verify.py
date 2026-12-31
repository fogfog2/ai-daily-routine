"""Decode all frames, verify result images, timestamps, scores and speech level."""

import json
import math
import re
import subprocess
from zipfile import ZipFile

import av
import numpy as np
from PIL import Image
from imageio_ffmpeg import get_ffmpeg_exe
from pypdf import PdfReader

from film import OUT, WORK, C, CASES, END, FPS, RAW, pic, caption, splits, seconds

movie = OUT / "overview.mp4"
with av.open(str(movie)) as m:
    v, a, s = m.streams
    assert (v.width, v.height, v.average_rate, v.codec_context.name) == (
        1080,
        1920,
        FPS,
        "h264",
    )
    assert a.rate == 48000 and a.codec_context.name == "aac"
    assert s.metadata["language"] == "kor" and a.metadata["language"] == "kor"
    assert abs(float(a.duration * a.time_base) - END) < 0.04
    targets = {0, math.ceil(END * FPS) - 1}
    for j, q in enumerate(C):
        for t in (q["start"], q["end"], splits.get(j, [None, q["start"]])[1]):
            targets.update(round(t * FPS) + d for d in (-1, 1))
    samples = []
    for j, frame in enumerate(m.decode(video=0)):
        assert abs(frame.time - j / FPS) < 0.001
        if j in targets:
            samples.append(frame.to_image().resize((135, 240)))
    assert j + 1 == math.ceil(END * FPS)
    print(j + 1, "frames,", END, "seconds, checked", len(samples), "cuts")
    for i in range(0, len(samples), 60):
        page = Image.new("RGB", (1350, 1440))
        for n, img in enumerate(samples[i : i + 60]):
            page.paste(img, (n % 10 * 135, n // 10 * 240))
        page.save(WORK / f"cuts-{i}.jpg", quality=95)
rows = (OUT / "ko.vtt").read_text("utf8").strip().split("\n\n")[1:]
script = (OUT / "script.txt").read_text("utf8")
pos = 0
for i, q in enumerate(C):
    assert seconds(q["start"])[3:8] + "  " + q["text"] in script
    boundaries = [q["start"], q["end"]]
    if i in splits:
        boundaries.insert(1, splits[i][1])
    parts = []
    for l, r in zip(boundaries, boundaries[1:]):
        stamps, words = rows[pos].splitlines()
        assert r > l and stamps == seconds(l) + " --> " + seconds(r)
        assert words == caption(i, l)
        parts.append(words)
        pos += 1
    assert " ".join(parts) == q["text"]
assert pos == len(rows)
print(len(C), "sentences,", pos, "captions")
for k, methods in CASES.items():
    for name, scores in methods.items():
        for j, roi in enumerate([np.s_[:, :], np.s_[144:304, 144:304]]):
            diff = RAW[k + "_" + name][roi].astype(float) - RAW["gt"][roi]
            assert (
                abs(20 * math.log10(255 / np.sqrt(np.mean(diff**2))) - scores[j]) < 1e-6
            )
for p in (OUT / "samples").glob("*.png"):
    expected = pic(p.stem.split("-")[0], False, "-err" in p.stem)
    assert np.array_equal(expected, Image.open(p))
assert len(list((OUT / "samples").glob("*.png"))) == 25
assert len(PdfReader(OUT / "notes.pdf").pages) == 3
for i in range(1, 4):
    assert Image.open(OUT / f"figure-{i}.png").size == (3000, 1750)
with ZipFile(OUT / "experiment.zip") as z:
    assert z.testzip() is None
    for name in z.namelist():
        if not name.endswith((".jpg", ".npz")):
            assert not re.search(rb"[A-Z]:[\\/]|/Users/|/home/", z.read(name))
    assert json.loads(z.read("results.json"))["cases"] == CASES
probe = subprocess.run(
    [
        get_ffmpeg_exe(),
        "-hide_banner",
        "-i",
        movie,
        "-vn",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json",
        "-f",
        "null",
        "-",
    ],
    capture_output=True,
    check=True,
)
v = json.loads(re.search(rb'\{\s*"input_i"[^}]+\}', probe.stderr).group())
assert abs(float(v["input_i"]) + 16) < 0.8 and float(v["input_tp"]) < 0
print("Loudness", v["input_i"], "LUFS. True peak", v["input_tp"], "dBTP.")
