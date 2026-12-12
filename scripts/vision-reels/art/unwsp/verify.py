"""Full decode, timestamps, narration script, print plates and download bundle."""

import json, re, subprocess, zipfile
from math import ceil
import av
import numpy as np
from graphics import HERE, OUT, WORK, DATA
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from voice_track import script
from voice import stamp
from experiment import generate


def check_experiment():
    assert DATA == generate()
    with zipfile.ZipFile(OUT / "experiment.zip") as z:
        assert z.testzip() is None
        assert json.loads(z.read("values.json")) == DATA
        for f in ("experiment.py", "experiment.md"):
            assert (
                z.read("README.md" if f.endswith("md") else f)
                == (HERE / f).read_bytes()
            )
    for n in range(1, 4):
        with Image.open(OUT / f"figure-{n}.png") as im:
            assert im.size == (3000, 1670)
            im.verify()
    cues = json.loads((WORK / "timeline.json").read_text("utf8"))
    last = 0
    vtt = (OUT / "ko.vtt").read_text("utf8")
    for q in cues:
        assert last <= q["start"] < q["end"] < q["until"]
        last = q["end"]
        assert (
            f"{stamp(round(q['start'] * 1000))} --> {stamp(round(q['end'] * 1000))}\n{q['text']}"
            in vtt
        )
    print(len(cues), "cues, numerical model, figures and raw data verified", flush=True)


def check_film():

    cues = json.loads((WORK / "timeline.json").read_text("utf-8"))
    mp4 = OUT / "overview.mp4"
    assert [line[1] for part in script() for line in part["lines"]] == [
        q["text"] for q in cues
    ]
    vtt = (OUT / "ko.vtt").read_text("utf-8")
    transcript = (OUT / "script.txt").read_text("utf-8")
    assert len(cues) == vtt.count(" --> ") == 45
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
            abs(duration - a.duration * a.time_base) < 0.05 and round(duration) == 267
        )
        assert v.frames == ceil(cues[-1]["until"] * 24)
        sheet = Image.new("RGB", (6 * 193, 5 * 343))
        cuts = [round(q["start"] * 24) for q in cues if q["index"] == 0]
        check = sorted(
            set(
                [0, v.frames - 1]
                + [s + i for s in cuts[1:] for i in (-10, 10)]
                + [round((q["start"] + q["end"]) * 12) for q in cues if q["index"] == 2]
            )
        )
        for j, frame in enumerate(movie.decode(v)):
            if j in check:
                idx = check.index(j)
                sheet.paste(
                    frame.to_image().resize((192, 342)),
                    (193 * (idx % 6), 343 * (idx // 6)),
                )
            assert abs(frame.time - j / 24) < 0.001
            if j % 48 == 0:
                assert np.std(frame.to_ndarray(format="gray")) > 8
        assert j + 1 == v.frames
        sheet.save(WORK / "cut-check.jpg", quality=94)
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
