"""Preflight checks for the source measurements and the deliverables of episode 56."""

import json
import re
import subprocess
import zipfile
from math import ceil

import av
import numpy as np
from base import BIAS, DATA, HERE, INFO, OUT, PERM, REC, WORK, F, Z
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from voice_track import script


def check_experiment():
    # Keep static captions, labels, and the browser specimen tied to this run.
    assert Z.shape == (600, 24, 4)
    cx, cy, co, si, h, r = F["geometry"].T
    assert np.allclose(co**2 + si**2, 1)
    assert np.allclose(cx[::2], cx[1::2]) and np.allclose(cy[::2], cy[1::2])
    area = np.pi * r**2 + 4 * h * r
    assert np.allclose(area[::2], area[1::2])
    assert round(float(area[481]), 1) == 334
    assert np.allclose(Z[481, 0], [-0.446, -0.196, 0.039, -0.081], atol=0.0005)
    assert np.mean(F["field"][480:, 0]).round(3) == np.float32(0.103)
    mae, delta, broken, _ = INFO["case_metrics"]
    assert round(mae, 3) == 0.156 and delta < 0.000006 and round(broken, 2) == 6.13
    assert DATA["probs"][0] < 0.5 <= DATA["probs"][1] and DATA["probs"][3] < 0.5
    for j in range(2):
        runs = REC[5 * j : 5 * j + 5]
        assert [r["seed"] for r in runs] == list(range(270, 275))
        assert round(sum(r["correct"] for r in runs) / 6, 1) == (68, 96.8)[j]
        assert sum(r["flips"] for r in runs) == (4154, 0)[j]
    case = json.loads((HERE / "model-481.json").read_text("utf-8"))
    assert np.array_equal(Z[481], case["z"]) and np.array_equal(PERM, case["perm"])
    assert case["b"] == BIAS[481, 0]
    with zipfile.ZipFile(OUT / "experiment.zip") as z:
        assert z.testzip() is None
        for name in [
            "summary.json",
            "weights.npz",
            "reader.npz",
            "fields.csv",
            "readers.csv",
        ]:
            assert z.read(name) == (WORK / name).read_bytes()
        assert z.read("experiment.py") == (HERE / "experiment.py").read_bytes()
    for n in range(1, 4):
        with Image.open(OUT / f"figure-{n}.png") as im:
            assert im.size == (3000, 1750)
            im.verify()
    print("Measurements, browser model, figures and raw data verified", flush=True)


def check_film():
    cues = json.loads((WORK / "timeline.json").read_text("utf-8"))
    mp4 = OUT / "overview.mp4"
    assert [line[1] for part in script() for line in part["lines"]] == [
        q["text"] for q in cues
    ]
    vtt = (OUT / "ko.vtt").read_text("utf-8")
    transcript = (OUT / "script.txt").read_text("utf-8")
    assert len(cues) == vtt.count(" --> ") == 41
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
            abs(duration - a.duration * a.time_base) < 0.05 and round(duration) == 270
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
