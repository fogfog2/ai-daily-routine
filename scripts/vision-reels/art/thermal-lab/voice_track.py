import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "vit"))
from speech import load_engine, narrate, stamp  # noqa: F401

ROOT = HERE.parents[4]
RUNTIME = ROOT / "video-runtime"


def script(n):
    for i, text in enumerate(
        (HERE / f"{n}.txt").read_text("utf8").strip().split("\n\n")
    ):
        heading, *lines = text.splitlines()
        title, detail = heading.split("|")
        yield {
            "scene": i,
            "title": title,
            "detail": detail,
            "lines": [
                [re.sub(r"\[([^/]+?)/([^\]]+?)\]", rf"\{k}", line) for k in (2, 1)]
                for line in lines
            ],
        }


if __name__ == "__main__":
    model = RUNTIME / "supertonic-3"
    engine = load_engine(model)
    for n in map(int, sys.argv[1:]):
        narrate(model, RUNTIME / "thermal-lab" / str(n), list(script(n)), engine=engine)
