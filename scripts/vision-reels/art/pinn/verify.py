"""Preflight checks for the source measurements and the deliverables of episode 57."""

import json
import re
import subprocess
import zipfile
from math import ceil

import av
import numpy as np
from base import (
    DATA,
    ERRORS,
    GRID,
    HERE,
    MEANS,
    METHODS,
    MODELS,
    OBS,
    OUT,
    REF,
    WORK,
    measure,
)
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from voice_track import script


def check_experiment():
    assert len(OBS) == 18 and OBS[:, 1].max() == 6
    assert DATA["checks"].shape == (256, 2)
    assert np.allclose(REF[::100, 50], [70, 30.30764962])
    assert np.allclose(REF[OBS[:, 1].astype(int) * 5, OBS[:, 0].astype(int)], OBS[:, 2])
    assert np.allclose(REF[:, [0, -1]], 20)
    assert np.allclose([v[-1, 50] for v in MODELS], [21.68, 30.32, 40.30], atol=0.005)
    nets = json.loads((HERE / "networks.json").read_text("utf8"))
    for j, a in enumerate(METHODS):
        for (w, b), n in zip(nets[str(a)], (0, 2, 4), strict=True):
            assert np.array_equal(w, DATA[f"net_{a}_{n}.weight"]) and np.array_equal(
                b, DATA[f"net_{a}_{n}.bias"]
            )
        for seed in range(570, 575):
            t = GRID[seed, a]
            assert np.allclose(t[:, [0, -1]], 20)
            delta = np.abs(t - REF)[31:, 1:-1]
            assert (
                delta.size == 6930 and abs(delta.mean() - ERRORS[j, seed - 570]) < 1e-10
            )
        assert abs(MEANS[j, 1] - ERRORS[j].mean()) < 1e-10
    assert [round(x, k) for x, k in zip(MEANS[:, 1], (2, 3, 2), strict=True)] == [
        2.81,
        0.016,
        5.30,
    ]
    value, dt, dxx = measure(40, 12)
    assert abs(value - MODELS[1][60, 40]) < 1e-10 and round(dt - 80 * dxx, 4) == 0.0055
    with zipfile.ZipFile(OUT / "experiment.zip") as z:
        assert z.testzip() is None
        for name in ["summary.json", "data.npz", "observations.csv", "scores.csv"]:
            assert z.read(name) == (WORK / name).read_bytes()
        assert z.read("experiment.py") == (HERE / "experiment.py").read_bytes()
    for n in range(1, 4):
        with Image.open(OUT / f"figure-{n}.png") as im:
            assert im.size == (3000, 1750)
            im.verify()
    print("Measurements, browser models, figures and raw data verified", flush=True)


def check_film():
    cues = json.loads((WORK / "timeline.json").read_text("utf-8"))
    mp4 = OUT / "overview.mp4"
    assert [line[1] for part in script() for line in part["lines"]] == [
        q["text"] for q in cues
    ]
    vtt = (OUT / "ko.vtt").read_text("utf-8")
    transcript = (OUT / "script.txt").read_text("utf-8")
    assert len(cues) == vtt.count(" --> ") == 40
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
            abs(duration - a.duration * a.time_base) < 0.05 and round(duration) == 306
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
    print(j + 1, "frames", duration, "seconds", loud, "LUFS", peak, "dBTP")


if __name__ == "__main__":
    check_experiment()
    check_film()
