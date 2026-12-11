"""Time each shot from the actual Korean narration, preserving natural pauses."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from supertonic import TTS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from voice import PROFILE, spoken_wave, stamp


def load_engine(model):
    return TTS(
        model=PROFILE["model"],
        model_dir=model,
        auto_download=False,
        intra_op_num_threads=2,
        inter_op_num_threads=1,
    )


def narrate(model, work, story=None, engine=None):
    work.mkdir(parents=True, exist_ok=True)
    if engine is None:
        engine = load_engine(model)
    style = engine.get_voice_style(PROFILE["voice"])
    rate = engine.sample_rate
    if story is None:
        story = json.loads((HERE / "story.json").read_text("utf8"))
    chunks = [np.zeros(round(rate * 0.32))]
    cursor = len(chunks[0])
    timeline, captions, transcript = [], [], []
    for scene in story:
        transcript.append("\n" + scene["title"])
        for index, line in enumerate(scene["lines"]):
            key = hashlib.sha256(
                json.dumps([line[0], PROFILE], sort_keys=True).encode()
            ).hexdigest()[:16]
            clip = work / f"{key}.wav"
            if not clip.exists():
                np.random.seed(int(key[:8], 16))
                sf.write(clip, spoken_wave(line[0], engine, style), rate)
            samples, sr = sf.read(clip)
            assert sr == rate and np.max(np.abs(samples)) > 0.01
            start = cursor / rate
            end = (cursor + len(samples)) / rate
            is_last = index == len(scene["lines"]) - 1
            silence = np.zeros(
                round(rate * (0.62 if is_last else PROFILE["pauseSeconds"]))
            )
            chunks.extend([samples, silence])
            cursor += len(samples) + len(silence)
            timeline.append(
                dict(
                    scene=scene["scene"],
                    title=scene["title"],
                    index=index,
                    start=start,
                    end=end,
                    until=cursor / rate,
                    text=line[-1],
                )
            )
            t = stamp(round(start * 1000))
            captions.append(f"{t} --> {stamp(round(end * 1000))}\n{line[-1]}")
            transcript.append(f"{t[3:8]}  {line[-1]}")
        print(scene["scene"], round(cursor / rate, 2), flush=True)
    sf.write(work / "voice.wav", np.concatenate(chunks), rate)
    (work / "timeline.json").write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2), "utf8"
    )
    (work / "ko.vtt").write_text("WEBVTT\n\n" + "\n\n".join(captions) + "\n", "utf8")
    (work / "script.txt").write_text("\n".join(transcript).strip() + "\n", "utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    narrate(args.model, args.work)
