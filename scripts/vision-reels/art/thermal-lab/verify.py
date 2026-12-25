"""Independent recomputation from arrays, checks of muxed video, captions and release files."""

import json
import re
import subprocess
import sys
import zipfile
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import numpy as np
from graphics import DATA, HERE, OUT, RAW, ST, WORK, N
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from voice_track import script, stamp


def check_experiment():
    with zipfile.ZipFile(OUT / "experiment.zip") as z:
        assert z.testzip() is None
        assert set(z.namelist()) == {
            "README.md",
            "experiment.py",
            "protocol.md",
            "data.npz",
            "summary.json",
        }
        for f in ("experiment.py", "protocol.md", "data.npz", "summary.json"):
            assert (
                z.read(f)
                == ((WORK if f.endswith(("npz", "json")) else HERE) / f).read_bytes()
            )
        if "--repeat" in sys.argv:
            with TemporaryDirectory(dir=WORK) as tmp:
                z.extract("experiment.py", tmp)
                subprocess.run(
                    [sys.executable, "experiment.py", str(N), "rerun"],
                    cwd=tmp,
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
                assert (
                    json.loads((Path(tmp) / "rerun/summary.json").read_text()) == DATA
                )
                with np.load(Path(tmp) / "rerun/data.npz") as again:
                    for k in RAW.files:
                        np.testing.assert_array_equal(again[k], RAW[k])
    if N == 68:
        target = RAW["target"][-256:]
        err = np.sqrt(((ST - target) ** 2).mean((1, 2))) * 20
        np.testing.assert_allclose(
            DATA["peaks"], 20 + 20 * ST.max(2).mean(1), rtol=1e-6
        )
        assert min(err) == err[1] and [round(float(err[i]), 2) for i in (0, 1, 32)] == [
            3.01,
            1.65,
            3.68,
        ]
        assert list(
            np.round(
                20
                + 20
                * np.array([ST[0, 0, 40], RAW["neighbor"][0, 40], ST[1, 0, 40]], float),
                1,
            )
        ) == [24.8, 26.2, 25.8]
    elif N == 69:
        err = np.sqrt(((ST - RAW["target"]) ** 2).mean((1, 2))) * 20
        base = np.sqrt(((RAW["baseline"] - RAW["target"]) ** 2).mean((1, 2))) * 20
        assert np.round(base.astype(float), 2).tolist() == [3.19, 4.73]
        assert np.round(err.astype(float), 2).tolist() == [0.19, 5.07]
    else:
        np.testing.assert_array_equal(ST[0, 0], ST[0, 1])
        rmses = np.sqrt(((ST[-1, :, :, None, :] - RAW["bank"]) ** 2).mean(-1)) * 20
        err = rmses.min(-1).mean(-1)
        np.testing.assert_array_equal(rmses.argmin(-1), RAW["ids"])
        assert np.round(err.astype(float), 2).tolist() == [1.95, 6.38]
    np.testing.assert_allclose(err, DATA["scores"], rtol=1e-6)
    probe = json.loads((HERE / f"probe-{N}.json").read_text("utf8"))
    assert DATA["scores"] == probe["scores"]
    np.testing.assert_allclose(probe["right"], ST[:, 1, 0] if N == 70 else ST[:, 0])
    for i in range(1, 4):
        with Image.open(OUT / f"figure-{i}.png") as fig:
            assert fig.size == (3000, 1740)
            fig.verify()
    assert Image.open(OUT / "overview.preview.jpg").size == (1080, 1920)
    cues = json.loads((WORK / "timeline.json").read_text("utf8"))
    vtt = (OUT / "ko.vtt").read_text("utf8")
    last = 0
    for q in cues:
        assert last <= q["start"] < q["end"] < q["until"]
        last = q["end"]
        assert (
            f"{stamp(round(q['start'] * 1000))} --> {stamp(round(q['end'] * 1000))}\n{q['text']}"
            in vtt
        )
    print(N, len(cues), "cues, metrics, figures and data OK", flush=True)


def check_film():

    cues = json.loads((WORK / "timeline.json").read_text("utf-8"))
    mp4 = OUT / "overview.mp4"
    assert [line[1] for part in script(N) for line in part["lines"]] == [
        q["text"] for q in cues
    ]
    vtt = (OUT / "ko.vtt").read_text("utf-8")
    transcript = (OUT / "script.txt").read_text("utf-8")
    assert len(cues) == vtt.count(" --> ")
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
        assert abs(duration - a.duration * a.time_base) < 0.055 and duration >= 60
        assert v.frames == ceil(cues[-1]["until"] * 24)
        cuts = [round(q["start"] * 24) for q in cues if q["index"] == 0]
        check = sorted(
            set(
                [0, v.frames - 1]
                + [s + i for s in cuts[1:] for i in (-10, 10)]
                + [round((q["start"] + q["end"]) * 12) for q in cues if q["index"] == 2]
            )
        )
        sheet = Image.new("RGB", (6 * 193, ceil(len(check) / 6) * 343))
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
