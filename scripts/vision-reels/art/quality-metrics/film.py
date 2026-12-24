"""Render chapters on the audio sample clock, using two-pass integrated loudness."""

from concurrent.futures import ProcessPoolExecutor
from scenes import (
    CUES,
    WORK,
    OUT,
    FPS,
    frame,
    opening_frames,
    Image,
    W,
    H,
)
from graphics import *
import math, sys, subprocess
from imageio_ffmpeg import get_ffmpeg_exe
import av
import soundfile as sf
from scipy.signal import resample_poly


def encode(s):
    ids = [i for i, q in enumerate(CUES) if q["scene"] == s]
    if s == 0:
        assert len(opening_frames()) == 99
    f0 = math.ceil(CUES[ids[0]]["start"] * FPS) if s else 0
    f1 = math.ceil(CUES[ids[-1]]["until"] * FPS)
    idx = ids[0]
    with av.open(str(WORK / f"part{s}.mp4"), "w") as video:
        stream = video.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = W, H, "yuv420p"
        stream.options = {
            "crf": "16",
            "preset": "fast",
            "threads": "4",
            "g": "48",
            "bf": "2",
        }
        for j in range(f0, f1):
            t = j / FPS
            if t >= CUES[idx]["until"]:
                idx += 1
            pic = frame(idx, t)
            for packet in stream.encode(av.VideoFrame.from_image(pic)):
                video.mux(packet)
        for packet in stream.encode():
            video.mux(packet)
    print("chapter", s + 1, f1 - f0, flush=True)


def sound():
    voice, rate = sf.read(WORK / "voice.wav")
    wave = resample_poly(voice, 160, 147)
    assert rate == 44100
    click, sr = sf.read(next(WORK.glob("music-2.5s-*.wav")))
    assert sr == 48000
    click = click.mean(1)
    peak = int(np.argmax(abs(click)))
    for when, vol in [
        (0.153, 0.52),
        (CUES[4]["start"] - 0.26, 0.41),
        (CUES[33]["start"] - 0.25, 0.36),
    ]:
        i = round(when * sr) - peak
        clip = click[max(0, -i) :]
        i = max(0, i)
        wave[i : i + len(clip)] += clip * vol
    assert abs(wave).max() < 1.1
    sf.write(WORK / "mix.wav", wave, 48000, subtype="FLOAT")
    ff = get_ffmpeg_exe()
    af = "loudnorm=I=-16:TP=-1.8:LRA=7"
    r = subprocess.run(
        [
            ff,
            "-nostats",
            "-i",
            WORK / "mix.wav",
            "-af",
            af + ":print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    vals = json.JSONDecoder().raw_decode(
        r.stderr.decode().split("[Parsed_loudnorm")[-1].split("]", 1)[1].strip()
    )[0]
    af += ":measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true".format(
        **vals
    )
    subprocess.run(
        [
            ff,
            "-v",
            "error",
            "-y",
            "-i",
            WORK / "mix.wav",
            "-af",
            af,
            "-ar",
            "48000",
            "-b:a",
            "160k",
            "-c:a",
            "aac",
            WORK / "ko.m4a",
        ],
        check=True,
    )


def cover():
    im = Image.new("RGB", (1080, 1920), BG)
    txt(im, 62, 114, "AI CONCEPTS    /    VISION", 40, A, "e")
    box(im, 60, 187, 960, 3, LINE)
    txt(im, 50, 349, "화질 점수는", 110, INK, "h")
    txt(im, 50, 509, "왜 같을까?", 127, GOLD, "h")
    im.paste(picture("studio", 1080, 720), (0, 666))
    for j, k in enumerate(KEY):
        x = 60 + 501 * j
        im.paste(picture(k, 459, 183, (150, 0, 390, 96)), (x, 1454))
        txt(im, x, 1700, ["A   밝기 이동", "B   잡음"][j], 40, COL[j])
        txt(im, x, 1804, f"{R[k]['psnr']:.2f} dB", 70, INK, "e")
    im.save(OUT / "overview.preview.jpg", quality=94, subsampling=0)


def mux():
    assert (WORK / "lens.mp4").is_file()
    parts = []
    for i in range(8):
        with av.open(str(WORK / f"part{i}.mp4")) as chapter:
            seconds = chapter.streams.video[0].frames / FPS
        parts.append(f"file part{i}.mp4\nduration {seconds:.9f}\n")
    (WORK / "parts.txt").write_text("".join(parts))
    subprocess.run(
        [
            get_ffmpeg_exe(),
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
            "-movflags",
            "+faststart",
            OUT / "overview.mp4",
        ],
        check=True,
    )
    for name in ("ko.vtt", "script.txt"):
        (OUT / name).write_text(
            (WORK / name).read_text(encoding="utf8"), encoding="utf8", newline="\n"
        )


if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else "all"
    if task in ["all", "body"]:
        cover()
        sound()
        with ProcessPoolExecutor(max_workers=3) as pool:
            list(pool.map(encode, range(1, 8)))
    if task in ["all", "intro"]:
        encode(0)
    if task in ["all", "intro", "mux"]:
        mux()
