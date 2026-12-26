"""Check the actual movie, cue boundaries, cached voice samples and numeric results."""

import hashlib
import json
import math
import subprocess

import av
import experiment
import numpy as np
import soundfile as sf
from film import CUES, FF, FPS, PROFILE, TOTAL, WORK
from narrate import HERE, script
from PIL import Image
from voice import stamp


def verify():
    assert experiment.run() == json.loads((HERE / "results.json").read_text("utf8"))
    edition = json.loads(
        (HERE.parents[1] / "flashattention-online.json").read_text("utf8")
    )["edition"]
    assert edition["seconds"] == round(TOTAL)
    words = [line for s in script() for line in s["lines"]]
    assert len(words) == len(CUES)
    samples, sr = sf.read(WORK / "voice.wav")
    assert abs(len(samples) / sr - TOTAL) < 1e-6
    transcript = (WORK / "script.txt").read_text("utf8")
    vtt = (WORK / "ko.vtt").read_text("utf8").strip().split("\n\n")
    assert vtt[0] == "WEBVTT" and len(vtt) == 1 + len(words)
    prev = 0
    for q, (said, shown), cue in zip(CUES, words, vtt[1:]):
        assert prev < q["start"] < q["end"] < q["until"]
        prev = q["end"]
        key = hashlib.sha256(
            json.dumps([said, PROFILE], sort_keys=True).encode()
        ).hexdigest()[:16]
        wave, rate = sf.read(WORK / f"{key}.wav")
        assert sr == rate and np.array_equal(
            wave, samples[round(sr * q["start"]) : round(sr * q["end"])]
        )
        start, end = [stamp(round(1000 * q[k])) for k in ("start", "end")]
        assert shown == q["text"] and cue == f"{start} --> {end}\n{shown}"
        assert f"{start[3:8]}  {shown}" in transcript
    path = WORK / "overview.mp4"
    with av.open(str(path)) as movie:
        v, a = movie.streams.video[0], movie.streams.audio[0]
        assert (v.width, v.height, v.name, v.pix_fmt, v.average_rate) == (
            1080,
            1920,
            "h264",
            "yuv420p",
            FPS,
        )
        assert (a.name, a.rate, a.metadata["language"]) == ("aac", 48000, "kor")
        dur = float(v.time_base * v.duration)
        adur = float(a.time_base * a.duration)
        assert abs(dur - adur) < 1 / FPS and abs(adur - TOTAL) < 0.025
        inspect = sorted(
            {
                0,
                v.frames - 1,
                *[
                    int(q["start"] * FPS) + d
                    for q in CUES
                    if q["scene"] and not q["index"]
                    for d in (-3, 3)
                ],
                *[
                    round((q["start"] + q["end"]) * FPS / 2)
                    for q in CUES
                    if q["index"] == 3
                ],
            }
        )
        sheet = Image.new("RGB", (6 * 246, 3 * 435))
        err = 0
        for j, f in enumerate(movie.decode(v)):
            err = max(err, abs(f.time - j / FPS))
            if j in inspect:
                i = inspect.index(j)
                sheet.paste(
                    f.to_image().resize((243, 432)), (i % 6 * 246, i // 6 * 435)
                )
            if j % FPS == 0:
                assert np.std(f.to_ndarray(format="gray")) > 12
        assert j + 1 == v.frames == math.ceil(FPS * TOTAL) and err < 0.002
        sheet.save(WORK / "cuts.jpg", quality=95)
        report = {
            "frames": v.frames,
            "video": dur,
            "audio": adur,
            "maxFrameTimeError": err,
            "captions": len(words),
        }
    cmd = [FF, "-hide_banner", "-nostats", "-i", path, "-vn"]
    raw = subprocess.check_output(
        [*cmd, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
        stderr=subprocess.DEVNULL,
    )
    data = np.frombuffer(raw, dtype="<f4")
    for q in CUES:
        wave = data[round(q["start"] * 16000) : round(q["end"] * 16000)]
        assert np.mean(wave**2) ** 0.5 > 0.01
    stderr = subprocess.run(
        [*cmd, "-af", PROFILE["audioFilter"] + ":print_format=json", "-f", "null", "-"],
        check=True,
        capture_output=True,
    ).stderr
    levels = json.loads(stderr[stderr.rindex(b"{") : stderr.rindex(b"}") + 1])
    report.update(LUFS=float(levels["input_i"]), dBTP=float(levels["input_tp"]))
    print(report)
    assert abs(report["LUFS"] + 16) < 0.6 and report["dBTP"] < -1
    (WORK / "qa.json").write_text(json.dumps(report, indent=2), "utf8")


if __name__ == "__main__":
    verify()
