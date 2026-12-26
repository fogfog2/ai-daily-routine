"""Build the 30th lesson from sentence audio. Never stretch the spoken track."""

import json
import math
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import av
import draw
from imageio_ffmpeg import get_ffmpeg_exe
from narrate import OUT, WORK, script
from voice import PROFILE

FPS = 24
CUES = json.loads((WORK / "timeline.json").read_text("utf8"))
STARTS = [0] + [x["start"] for x in CUES if not x["index"] and x["scene"]]
TOTAL = CUES[-1]["until"]
FF = get_ffmpeg_exe()


def sound():
    af = PROFILE["audioFilter"]
    measurement = subprocess.run(
        [
            FF,
            "-hide_banner",
            "-nostats",
            "-i",
            WORK / "voice.wav",
            "-af",
            af + ":print_format=json",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
    )
    levels = json.loads(
        measurement.stderr[
            measurement.stderr.rindex(b"{") : measurement.stderr.rindex(b"}") + 1
        ]
    )
    af += (
        ":measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}"
        ":measured_thresh={input_thresh}:offset={target_offset}:linear=true"
    ).format(**levels)
    # Dynamic loudnorm can pad its last analysis window. Trim only the excess silence.
    af += f",aresample={PROFILE['sampleRate']},atrim=end={TOTAL:.9f}"
    subprocess.run(
        [
            FF,
            "-v",
            "error",
            "-y",
            "-i",
            WORK / "voice.wav",
            "-af",
            af,
            "-ar",
            str(PROFILE["sampleRate"]),
            "-b:a",
            "160k",
            "-c:a",
            "aac",
            WORK / "ko.m4a",
        ],
        check=True,
    )


def encode(scene):
    lines = [q for q in CUES if q["scene"] == scene]
    first = math.ceil(STARTS[scene] * FPS)
    end = math.ceil(lines[-1]["until"] * FPS)
    i = 0
    with av.open(str(WORK / f"part{scene}.mp4"), "w") as out:
        stream = out.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = draw.W, draw.H, "yuv420p"
        stream.options = {
            "crf": "16",
            "preset": "fast",
            "threads": "4",
            "g": "48",
            "bf": "2",
        }
        for j in range(first, end):
            t = j / FPS
            if t >= lines[i]["until"]:
                i += 1
            pic = draw.frame(lines[i], t, TOTAL, STARTS)
            for packet in stream.encode(av.VideoFrame.from_image(pic)):
                out.mux(packet)
        for packet in stream.encode():
            out.mux(packet)
    print("scene", scene + 1, end - first, "frames", flush=True)
    return f"file part{scene}.mp4\nduration {(end - first) / FPS:.9f}\n"


def build():
    assert [line[1] for s in script() for line in s["lines"]] == [
        q["text"] for q in CUES
    ]
    assert [sum(q["scene"] == s for q in CUES) for s in range(len(STARTS))] == [
        6,
        8,
        6,
        6,
        5,
        7,
    ]
    draw.poster().save(WORK / "overview.preview.jpg", quality=94, subsampling=0)
    sound()
    with ProcessPoolExecutor(max_workers=3) as pool:
        playlist = "".join(pool.map(encode, range(len(STARTS))))
    (WORK / "parts.txt").write_text(playlist, "utf8")
    mux()


def mux():
    subprocess.run(
        [
            FF,
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-i",
            WORK / "parts.txt",
            "-i",
            WORK / "ko.m4a",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c",
            "copy",
            "-metadata:s:a:0",
            "language=kor",
            "-metadata",
            "title=FlashAttention · 점수표를 다 저장해야 할까?",
            "-movflags",
            "+faststart",
            WORK / "overview.mp4",
        ],
        check=True,
    )


def install():
    # Preserve the original media URL, article anchor and both sets of user ratings.
    for src, dst in (
        ("overview.mp4", "video.mp4"),
        ("overview.preview.jpg", "poster.jpg"),
        ("script.txt", "script.txt"),
        ("ko.vtt", "ko.vtt"),
    ):
        shutil.copyfile(WORK / src, OUT / dst)


if __name__ == "__main__":
    if "install" in sys.argv:
        from verify import verify

        verify()
        install()
    else:
        build()
