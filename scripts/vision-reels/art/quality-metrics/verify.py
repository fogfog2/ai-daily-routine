"""Check a released copy, from the exported archives to every decoded frame."""

from graphics import *
from scenes import CUES, FPS, DURATION
from zipfile import ZipFile
from imageio_ffmpeg import get_ffmpeg_exe
import av, subprocess, sys, math
from tempfile import TemporaryDirectory
from pypdf import PdfReader


def verify_experiment():
    with TemporaryDirectory(dir=WORK) as dst, ZipFile(OUT / "experiment.zip") as z:
        assert z.testzip() is None
        assert all(
            not any(
                sig in z.read(name) for sig in [b"C:\\Users", b"E:\\agent", b"E:/agent"]
            )
            for name in z.namelist()
            if name.endswith((".py", ".md", ".json"))
        )
        assert z.read("experiment.py") == (HERE / "experiment.py").read_bytes()
        for name in ["experiment.py", "reference.png"]:
            z.extract(name, dst)
        subprocess.run(
            [sys.executable, "experiment.py"],
            cwd=dst,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        results = json.loads((Path(dst) / "results.json").read_text())
        assert results["valid_windows"] == 145700 and results["realigned_mse"] == 0
        for key, row in R.items():
            for m, v in row.items():
                w = results["rows"][key][m]
                if v is None:
                    assert w is None
                else:
                    assert np.allclose(w, v, rtol=0, atol=1e-6)
            assert z.read(key + ".png") == (OUT / (key + ".png")).read_bytes()
            with (
                z.open(key + ".npz") as packed,
                np.load(packed) as a,
                np.load(Path(dst) / (key + ".npz")) as b,
            ):
                for k in b:
                    assert np.allclose(a[k], b[k])
    assert len(PdfReader(OUT / "quality-metrics.pdf").pages) == 3
    for i in range(1, 4):
        assert Image.open(OUT / f"figure-{i}.png").size == (3000, 1890)
    print("All exported measurements and figures verified.")


def verify_movie():
    from narrate import script
    from voice import stamp

    cues = [line[-1] for scene in script() for line in scene["lines"]]
    assert cues == [q["text"] for q in CUES]
    vtt = (OUT / "ko.vtt").read_text("utf8")
    text = (OUT / "script.txt").read_text("utf8")
    assert vtt.count("-->") == len(CUES) == 44
    end = 0
    for q in CUES:
        ts = stamp(round(1000 * q["start"]))
        assert f"{ts} --> {stamp(round(1000 * q['end']))}\n{q['text']}" in vtt
        assert f"{ts[3:8]}  {q['text']}" in text
        assert end < q["start"] < q["end"]
        end = q["end"]
    path = OUT / "overview.mp4"
    with av.open(str(path)) as movie:
        v, a = movie.streams.video[0], movie.streams.audio[0]
        assert (v.width, v.height, v.name, v.pix_fmt) == (1080, 1920, "h264", "yuv420p")
        assert a.rate == 48000 and a.name == "aac" and a.metadata["language"] == "kor"
        assert v.frames == math.ceil(DURATION * FPS)
        duration = float(v.duration * v.time_base)
        assert abs(duration - float(a.duration * a.time_base)) < 0.055
        check = sorted(
            {
                0,
                v.frames - 1,
                *[round((q["start"] + q["end"]) * 12) for q in CUES if q["index"] == 1],
                *[
                    round(q["start"] * 24) + offset
                    for q in CUES
                    if q["index"] == 0 and q["scene"]
                    for offset in [-4, 4]
                ],
            }
        )
        sheet = Image.new("RGB", (6 * 202, math.ceil(len(check) / 6) * 358))
        worst = 0
        for j, f in enumerate(movie.decode(v)):
            worst = max(worst, abs(f.time - j / 24))
            if j in check:
                pos = check.index(j)
                sheet.paste(
                    f.to_image().resize((200, 356)), (202 * (pos % 6), 358 * (pos // 6))
                )
            if j % 24 == 0:
                assert np.std(f.to_ndarray(format="gray")) > 10
        assert j + 1 == v.frames and worst < 0.01, worst
        sheet.save(WORK / "cuts.jpg", quality=95)
        report = dict(
            duration=duration, frames=v.frames, maxTimeError=worst, captions=len(CUES)
        )
    cmd = [get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(path), "-vn"]
    data = np.frombuffer(
        subprocess.check_output(
            [*cmd, "-ar", "16000", "-f", "f32le", "-"], stderr=subprocess.DEVNULL
        ),
        "<f4",
    )
    assert abs(len(data) / 16000 - duration) < 0.075
    for q in CUES:
        clip = data[round(16000 * q["start"]) : round(16000 * q["end"])]
        assert np.sqrt(np.mean(clip**2)) > 0.009
    r = subprocess.run(
        [
            *cmd,
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
    )
    lev = json.JSONDecoder().raw_decode(
        r.stderr.decode().split("[Parsed_loudnorm")[-1].split("]", 1)[1].strip()
    )[0]
    report.update(
        lufs=float(lev["input_i"]),
        peak=float(lev["input_tp"]),
        bytes=path.stat().st_size,
    )
    print(report)
    assert abs(report["lufs"] + 16) < 0.5 and report["peak"] < -0.8
    (WORK / "qa.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "movie" not in sys.argv:
        verify_experiment()
    if "experiment" not in sys.argv:
        verify_movie()
