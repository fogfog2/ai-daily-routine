"""A deterministic, single-block value projection test. Run with Python 3.10+."""

import json, math
from pathlib import Path

INPUTS = {"name": [1, 1], "indirect": [1, 0.8], "related": [1, 0], "shift": [1, 0.4]}
TABLE = {
    "source": "https://arxiv.org/html/2612.16657v1#S3.T1",
    "objects": {
        "no_feedback": 27.5,
        "feedback": 81.8,
        "MACE": 86.1,
        "name": 75.6,
        "short": 65.0,
    },
    "style": {"hm": [63.1, 66.0], "fid": [80.20, 95.51]},
}


def calc(x, mode, alpha):
    # Row-vector convention. The identity is the unmodified W_V.
    c, r = INPUTS["name"], INPUTS["related"]
    projection = sum(i * j for i, j in zip(c, r)) / sum(i * i for i in r)
    residual = [i - projection * j for i, j in zip(c, r)]
    axis = c if mode == "diagonal" else residual
    mag = math.hypot(*axis)
    if not mag:
        raise ValueError("No independent target direction")
    u = [v / mag for v in axis]
    strength = 0 if mode == "baseline" else alpha
    w = [[int(i == j) - strength * u[i] * u[j] for j in range(2)] for i in range(2)]
    y = [sum(v * w[i][j] for i, v in enumerate(x)) for j in range(2)]
    return {"W": w, "u": u, "value": y, "change": math.dist(x, y)}


def generate():
    rows = {}
    for mode in ("baseline", "diagonal", "protected"):
        rows[mode] = [
            {k: calc(x, mode, a / 100) for k, x in INPUTS.items()} for a in range(101)
        ]
    # Check both the shared target attenuation and the preservation counterexample.
    for a in range(101):
        d, p = rows["diagonal"][a], rows["protected"][a]
        assert math.isclose(d["name"]["value"][1], p["name"]["value"][1], abs_tol=1e-12)
        assert p["related"]["change"] == 0
        assert math.isclose(p["shift"]["change"], 0.4 * a / 100, abs_tol=1e-12)
    assert abs(rows["diagonal"][75]["related"]["value"][0] - 0.625) < 1e-12
    assert rows["protected"][75]["indirect"]["value"] == [1, 0.2]
    return {
        "inputs": INPUTS,
        "rows": rows,
        "paper_table1": TABLE,
        "attention_example": {"logits": [math.log(4), 0], "weights": [0.8, 0.2]},
    }


if __name__ == "__main__":
    Path("values.json").write_text(
        json.dumps(generate(), separators=(",", ":")) + "\n", "utf8"
    )
