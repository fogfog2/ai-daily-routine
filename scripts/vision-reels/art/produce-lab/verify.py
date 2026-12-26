"""Verify every frame, voice cue, loudness, measured output and printable bundle."""

import json, math, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import av
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
from pypdf import PdfReader
from film import timeline
from graphics import HERE, WORK, TOPICS, SITE, ROWS, Image, value, detail

sys.path.insert(0, str(HERE.parents[1]))
from voice import stamp


def check(n):
    m = TOPICS[n]
    folder = SITE / m["slug"]
    clip = folder / "overview.mp4"
    cues = timeline(n)
    assert list(folder.glob("*.mp4")) == [clip]
    assert Image.open(folder / "overview.preview.jpg").size == (1080, 1920)
    assert len(PdfReader(folder / "notes.pdf").pages) == 3
    for i in (1, 2, 3):
        im = Image.open(folder / f"figure-{i}.png")
        assert im.size == (3000, 1750)
        im.verify()
    with ZipFile(folder / "experiment.zip") as z:
        assert not z.testzip()
        for file in z.namelist():
            assert "/" not in file and "\\" not in file
            data = z.read(file)
            if file.endswith((".py", ".md", ".json")):
                assert not re.search(
                    rb"(?i)[ce]:[/\\]|/Users/", data.replace(b"https:/", b"")
                )
            if file in ("arrays.npz", "results.json"):
                assert data == (WORK / file).read_bytes()
            elif file != "README.md":
                assert data == (HERE / file).read_bytes()
    probe = json.loads((HERE / f"probe-{n}.json").read_text("utf8"))
    for i, r in enumerate(ROWS[n]):
        assert probe[i]["value"] == value(n, r) and probe[i]["detail"] == detail(n, i)
        err = np.linalg.norm(np.subtract(r["target"], r["output"]), axis=1)
        np.testing.assert_allclose(err, r["error"])
        assert r["correct"] == sum((err <= 3) & r["valid"] & np.array(r["keptMask"]))
    lines = (folder / "ko.vtt").read_text("utf8").strip().split("\n\n")
    script = (folder / "script.txt").read_text("utf8")
    assert lines[0] == "WEBVTT" and len(lines) == 1 + len(cues)
    with av.open(str(clip)) as f:
        v, a = f.streams.video[0], f.streams.audio[0]
        assert (v.width, v.height, v.average_rate, v.name, v.pix_fmt) == (
            1080,
            1920,
            24,
            "h264",
            "yuv420p",
        )
        assert (a.rate, a.name, a.metadata["language"]) == (48000, "aac", "kor")
        seconds = float(v.duration * v.time_base)
        assert abs(seconds - a.duration * a.time_base) < 0.055
        assert v.frames == math.ceil(24 * cues[-1]["until"]) and seconds > 60
        wanted = [0, *[math.ceil(q["start"] * 24) for q in cues], v.frames - 1]
        sheet = Image.new("RGB", (8 * 153, 3 * 272))
        for j, frame in enumerate(f.decode(v)):
            assert abs(frame.time - j / 24) < 0.001
            if j in wanted:
                ix = wanted.index(j)
                sheet.paste(
                    frame.to_image().resize((153, 272)), (ix % 8 * 153, ix // 8 * 272)
                )
            if j % 24 == 0:
                assert frame.to_ndarray(format="gray").std() > 15
        assert j + 1 == v.frames
        sheet.save(WORK / f"release{n}.jpg", quality=92)
    cmd = [get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(clip), "-vn"]
    pcm = np.frombuffer(
        subprocess.check_output(
            cmd + ["-ar", "16000", "-f", "f32le", "-"], stderr=subprocess.DEVNULL
        ),
        np.float32,
    )
    assert abs(len(pcm) / 16000 - seconds) < 0.08
    last = 0
    for q, cue in zip(cues, lines[1:]):
        a, b = q["start"], q["end"]
        assert last < a < b < seconds
        last = b
        ts = stamp(round(a * 1000))
        assert cue == f"{ts} --> {stamp(round(b * 1000))}\n{q['text']}"
        assert f"{ts[3:8]}  {q['text']}" in script
        assert np.sqrt(np.mean(pcm[round(a * 16000) : round(b * 16000)] ** 2)) > 0.01
    log = subprocess.run(
        cmd
        + ["-af", "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
        capture_output=True,
        check=True,
    ).stderr
    levels = json.loads(log[log.rindex(b"{") : log.rindex(b"}") + 1])
    loud, peak = float(levels["input_i"]), float(levels["input_tp"])
    assert abs(loud + 16) < 1 and peak < 0
    print(n, j + 1, seconds, loud, peak, flush=True)
    return dict(
        episode=n, frames=j + 1, seconds=seconds, cues=len(cues), LUFS=loud, dBTP=peak
    )


if __name__ == "__main__":
    with TemporaryDirectory(dir=WORK) as tmp:
        root = WORK / tmp
        with ZipFile(SITE / TOPICS[71]["slug"] / "experiment.zip") as z:
            z.extractall(root)
        subprocess.run([sys.executable, "experiment.py"], cwd=root, check=True)
        assert json.loads((root / "results.json").read_text("utf8")) == json.loads(
            (WORK / "results.json").read_text("utf8")
        )
        with np.load(root / "arrays.npz") as a, np.load(WORK / "arrays.npz") as b:
            assert a.files == b.files
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(check, TOPICS))
    (WORK / "qa.json").write_text(json.dumps(results, indent=2), "utf8")
