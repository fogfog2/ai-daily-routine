"""All cases are designed examples with single-token fruit labels."""

from pathlib import Path
import numpy as np
import json, sys, itertools

LABELS = ["배", "사과", "감", "자두"]
ROWS = [
    (1, 0, 0, 0),
    (1, 0, 2, 3),
    (1, 1, 1, 1),
    (0, 1, 1, 1),
    (1, 1, 0, 0),
    (0, 0, 0, 0),
]
NAMES = [
    "동료가 모두 배",
    "동료가 각자 다른 답",
    "다 같이 오답",
    "기준만 정답",
    "두 편으로 갈림",
    "다 같이 정답",
]


def score(row):
    x = np.array(row)
    a = (x[:, None] == x[None, :]).astype(int)
    n = int(a[0, 1:].sum())
    k = int(a[1, 2] + a[1, 3] + a[2, 3])
    d = (3 - n) / 3
    amb = (3 - k) / 3
    return dict(
        answers=[LABELS[i] for i in row],
        edges=a.tolist(),
        focal=n,
        peer=k,
        D=d,
        A=amb,
        I=(k - n) / 3,
        correct=bool(row[0] == 0),
    )


def main(folder):
    folder.mkdir(exist_ok=True, parents=True)
    rows = []
    for name, r in zip(NAMES, ROWS):
        rows.append(dict(name=name, **score(r)))
    grid = [score(r) for r in itertools.product(range(4), repeat=4)]
    assert all(np.isclose(r["D"], r["I"] + r["A"]) for r in grid)
    assert rows[0]["D"] == rows[1]["D"] == rows[3]["D"] == 1
    assert (
        rows[0]["I"] == rows[3]["I"] == 1 and rows[0]["correct"] != rows[3]["correct"]
    )
    fields = ["D", "A", "I", "correct"]
    np.savez_compressed(
        folder / "measures.npz",
        cases=ROWS,
        scores=[[r[k] for k in fields] for r in rows],
        all_answers=list(itertools.product(range(4), repeat=4)),
        all_scores=[[r[k] for k in fields] for r in grid],
    )
    (folder / "results.json").write_text(
        json.dumps(
            dict(truth="배", labels=LABELS, cases=rows), ensure_ascii=False, indent=2
        )
        + "\n",
        "utf8",
    )
    for r in rows:
        print(r["name"], *[round(r[k], 3) for k in fields])


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
