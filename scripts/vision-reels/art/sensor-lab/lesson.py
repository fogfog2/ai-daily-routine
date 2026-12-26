"""Paths and spoken/display scripts for the ten sensor lessons."""

import json
import re
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
RUN = ROOT / "video-runtime"
WORK = RUN / "sensor-lab"
SITE = ROOT / "ai-concepts/media/vision"


def cuts(n):
    chapters = (HERE / f"{n}.txt").read_text("utf8").strip().split("\n\n")
    for scene, chunk in enumerate(chapters):
        for shot, line in enumerate(chunk.splitlines()[1:]):
            for part, phrase in enumerate(re.split(r"(?<=[.?!]) +", line)):
                yield scene * 3 + shot, part, phrase


def story(n):
    chapters = (HERE / f"{n}.txt").read_text("utf8").strip().split("\n\n")
    assert len(chapters) == 6
    parts = []
    for j, chunk in enumerate(chapters):
        title, *lines = chunk.splitlines()
        lines = [phrase for shot, _, phrase in cuts(n) if shot // 3 == j]
        entries = [
            [re.sub(r"\[([^/]+)/([^\]]+)\]", rf"\{k}", line) for k in (2, 1)]
            for line in lines
        ]
        assert not any("[" in x or re.search("[0-9]", x) for x, y in entries), entries
        parts.append({"scene": j, "title": title, "lines": entries})
    return parts


@cache
def meta(n):
    return json.loads((HERE / "topics.json").read_text("utf8"))[str(n)]


def read(n, name):
    return json.loads((WORK / str(n) / name).read_text("utf8"))


def audio(numbers):
    sys.path.insert(0, str(HERE.parent / "vit"))
    from speech import load_engine, narrate

    engine = load_engine(RUN / "supertonic-3")
    for n in numbers:
        print("Episode", n, flush=True)
        narrate(RUN / "supertonic-3", WORK / str(n), story(n), engine)


if __name__ == "__main__":
    audio(list(map(int, sys.argv[1:])))
