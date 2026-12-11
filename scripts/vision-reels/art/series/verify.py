"""Decode every frame, check spoken intervals, loudness and the actual subtitle files."""

import json
import re
import subprocess
from concurrent.futures import ProcessPoolExecutor

import av
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
from series import WORK, get, read


def inspect(n):
    item = get(n)
    out = item["out"]
    mp4 = out / "overview.mp4"
    cues = read(item["work"] / "timeline.json")
    vtt = (out / "ko.vtt").read_text(encoding="utf8")
    script = (out / "script.txt").read_text(encoding="utf8")
    assert [l[-1] for c in item["story"] for l in c["lines"]] == [
        c["text"] for c in cues
    ]
    assert len(cues) == vtt.count(" --> ") == 18
    assert (out / "overview.preview.jpg").stat().st_size > 5000
    with av.open(str(mp4)) as v:
        s = v.streams.video[0]
        a = v.streams.audio[0]
        assert (s.width, s.height, s.codec_context.name, s.average_rate) == (
            720,
            1280,
            "h264",
            24,
        )
        assert (a.rate, a.metadata["language"], a.codec_context.name) == (
            48000,
            "kor",
            "aac",
        )
        sec = float(s.duration * s.time_base)
        assert sec > 60 and abs(sec - a.duration * a.time_base) < 0.05
        assert abs(sec - cues[-1]["until"]) < 0.05
        s.thread_count = 2
        for j, frame in enumerate(v.decode(s)):
            assert abs(float(frame.time) - j / 24) < 0.001
            if j % 48 == 0:
                assert np.std(frame.to_ndarray(format="gray")) > 8
        assert j + 1 == s.frames
    with av.open(str(mp4)) as v:
        expected = 0
        for af in v.decode(audio=0):
            assert abs(af.time - expected / 48000) < 0.0001, (
                n,
                af.time,
                expected / 48000,
            )
            expected += af.samples
    args = [get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(mp4), "-vn"]
    pcm = np.frombuffer(
        subprocess.check_output(
            args + ["-ar", "16000", "-f", "f32le", "-"], stderr=subprocess.DEVNULL
        ),
        dtype="<f4",
    )
    assert abs(len(pcm) / 16000 - sec) < 0.07
    for c in cues:
        assert c["text"] in script and c["text"] in vtt
        section = pcm[round(c["start"] * 16000) : round(c["end"] * 16000)]
        assert np.sqrt(np.mean(section**2)) > 0.01
    report = subprocess.run(
        args
        + ["-af", "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
        capture_output=True,
        check=True,
    ).stderr
    metrics = json.loads(re.search(rb'\{\s*"input_i".*?\}', report, re.DOTALL)[0])
    loud, peak = map(float, (metrics["input_i"], metrics["input_tp"]))
    print(n, round(sec, 2), loud, peak, flush=True)
    assert -18.0 < loud < -14.0 and peak < 0, (n, loud, peak)
    return {
        "no": n,
        "duration": sec,
        "size": mp4.stat().st_size,
        "lufs": loud,
        "peak": peak,
    }


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(inspect, range(34, 56)))
    (WORK / "qa.json").write_text(json.dumps(results, indent=2), "utf8")
    print(len(results), "OK")
