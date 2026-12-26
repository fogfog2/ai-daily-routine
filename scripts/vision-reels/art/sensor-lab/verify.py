"""Decode the full batch and verify the supporting files."""

import json
import re
import shutil
import subprocess
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from math import ceil

import av
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
from lesson import HERE, SITE, WORK, meta, story
from PIL import Image


def inspect(n):
    OUT = SITE / meta(n)["slug"]
    assert len(list(OUT.glob("*.mp4"))) == 1
    with zipfile.ZipFile(OUT / "experiment.zip") as archive:
        assert archive.testzip() is None
        for name in ("data.npz", "summary.json", "curves.csv"):
            assert archive.read(name) == (WORK / str(n) / name).read_bytes()
        assert archive.read("experiment.py") == (HERE / "experiment.py").read_bytes()
    for i in range(1, 4):
        with Image.open(OUT / f"figure-{i}.png") as p:
            assert p.size == (3000, 1750)
            p.verify()
    with Image.open(OUT / "overview.preview.jpg") as p:
        assert p.size == (1080, 1920)
    data = json.loads((OUT / "samples.json").read_text("utf8"))
    with np.load(WORK / str(n) / "data.npz") as truth:
        scores = json.loads((HERE / "scores.json").read_text("utf8"))[str(n)]
        np.testing.assert_allclose(scores, truth["scores"], rtol=1e-9)
        for k, v in data.items():
            assert np.allclose(np.asarray(v).reshape(truth[k].shape), truth[k], atol=1e-7)
    if shutil.which("pdfinfo"):
        info = subprocess.check_output(["pdfinfo", OUT / "notes.pdf"])
        assert re.search(rb"Pages:\s+3\b", info), info
    cues = json.loads((WORK / str(n) / "timeline.json").read_text("utf-8"))
    mp4 = OUT / "overview.mp4"
    assert [line[1] for part in story(n) for line in part["lines"]] == [
        q["text"] for q in cues
    ]
    vtt = (OUT / "ko.vtt").read_text("utf-8")
    transcript = (OUT / "script.txt").read_text("utf-8")
    assert len(cues) == vtt.count(" --> ") == sum(len(p['lines']) for p in story(n))
    with av.open(str(mp4)) as movie:
        v = movie.streams.video[0]
        a = movie.streams.audio[0]
        assert (v.width, v.height, v.average_rate, v.codec_context.name) == (
            1080,
            1920,
            24,
            "h264",
        )
        assert (a.rate, a.metadata["language"], a.codec_context.name) == (
            48000,
            "kor",
            "aac",
        )
        duration = float(v.duration * v.time_base)
        assert (
            abs(duration - a.duration * a.time_base) < 0.05
            and duration > 60
            and abs(duration - cues[-1]["until"]) < 0.05
        )
        assert v.frames == ceil(cues[-1]["until"] * 24)
        for j, frame in enumerate(movie.decode(v)):
            assert abs(frame.time - j / 24) < 0.001
            if j % 48 == 0:
                assert np.std(frame.to_ndarray(format="gray")) > 8
        assert j + 1 == v.frames
    ff = [get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(mp4), "-vn"]
    pcm = np.frombuffer(
        subprocess.check_output(
            [*ff, "-ar", "16000", "-f", "f32le", "-"], stderr=subprocess.DEVNULL
        ),
        dtype="<f4",
    )
    assert abs(len(pcm) / 16000 - duration) < 0.07
    for q in cues:
        assert q["text"] in vtt and q["text"] in transcript
        clip = pcm[round(q["start"] * 16000) : round(q["end"] * 16000)]
        assert np.sqrt(np.mean(clip**2)) > 0.01
    log = subprocess.run(
        [
            *ff,
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
    ).stderr
    metrics = json.loads(re.search(rb'\{\s*"input_i".*?\}', log, re.DOTALL)[0])
    loud, peak = map(float, (metrics["input_i"], metrics["input_tp"]))
    assert -18 < loud < -14 and peak < 0
    print(
        n, j + 1, "frames", duration, "seconds", loud, "LUFS", peak, "dBTP", flush=True
    )


if __name__ == "__main__":
    ns = list(map(int, sys.argv[1:])) or list(range(58, 68))
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(inspect, ns))
