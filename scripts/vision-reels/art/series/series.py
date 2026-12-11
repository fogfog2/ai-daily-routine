"""Read six-chapter scripts. [screen/voice] expands abbreviations and numbers."""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[1]
ROOT = STUDIO.parents[2]
RUNTIME = ROOT / "video-runtime"
WORK = RUNTIME / "series"
SITE = ROOT / "ai-concepts"
MEDIA = SITE / "media/vision"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


examples = {
    k: x
    for d in ["34-43", "44-55"]
    for k, x in read(STUDIO / f"prep-{d}/examples.json").items()
}


def line(x):
    words = [re.sub(r"\[([^/]+?)/([^\]]+?)\]", rf"\{i}", x) for i in [2, 1]]
    assert not re.search(r"[a-zA-Z0-9\[\]/]", words[0]), words
    return words


def get(n):
    header, *rows = (HERE / f"{n}.txt").read_text(encoding="utf8").strip().splitlines()
    key, name, title, method = header.split("|")
    spec = read(STUDIO / f"{key}.json")
    story = []
    for i, row in enumerate(rows):
        section, focus, *sentences = row.split("|")
        assert len(sentences) == 3 and all(sentences), row
        story.append(
            {
                "scene": i,
                "title": section,
                "focus": focus,
                "lines": [line(x) for x in sentences],
            }
        )
    assert len(story) == 6
    return {
        "key": key,
        "name": name,
        "title": title,
        "method": method,
        "story": story,
        "n": n,
        "data": examples[str(n)],
        "spec": spec,
        "work": WORK / str(n),
        "out": MEDIA / key,
    }


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "vit"))
    from speech import load_engine, narrate

    engine = load_engine(RUNTIME / "supertonic-3")
    for n in map(int, sys.argv[1:]):
        item = get(n)
        print(n, item["key"], flush=True)
        narrate(None, item["work"], item["story"], engine)
