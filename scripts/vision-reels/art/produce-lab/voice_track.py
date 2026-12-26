from pathlib import Path
import sys
import re

HERE = Path(__file__).resolve().parent
RUN = HERE.parents[4] / "video-runtime"
WORK = RUN / "produce-lab"


def script(n):
    sections = []
    for i, block in enumerate(
        (HERE / f"{n}.txt").read_text("utf8").strip().split("\n\n")
    ):
        title, *lines = block.splitlines()
        phrases = [
            [re.sub(r"\[([^/]+)/([^\]]+)\]", rf"\{j}", line) for j in (2, 1)]
            for line in lines
        ]
        assert not any(re.search(r"[\dA-Za-z\[]", a) for a, b in phrases)
        sections.append(dict(scene=i, title=title, lines=phrases))
    assert [len(section["lines"]) for section in sections] == [3, 4, 4, 4, 3, 3]
    return sections


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "vit"))
    from speech import load_engine, narrate

    model = RUN / "supertonic-3"
    engine = load_engine(model)
    for n in sys.argv[1:] or range(71, 76):
        print(n, flush=True)
        narrate(model, WORK / str(n), script(n), engine)
