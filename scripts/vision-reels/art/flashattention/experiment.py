"""One scalar attention row. Fix scores/V and vary blocking and rescaling only."""

import json
from math import exp, fsum, isclose, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "https://arxiv.org/pdf/2205.14135#page=6"
PAPER = {
    "source": SOURCE,
    "setup": "Fig. 2, left. A100, GPT-2 medium, N=1024, d=64, heads=16, batch=64, fwd+bwd",
    "order": ["Standard", "FlashAttention"],
    "HBM_GB": [40.3, 4.4],
    "runtime_ms": [41.7, 7.3],
}


def online(scores, values, width, correct=True):
    history = []
    m, denom, num = -float("inf"), 0.0, 0.0
    for i in range(0, len(scores), width):
        block = scores[i : i + width]
        top = max(m, max(block))
        alpha = exp(m - top) if correct else 1.0
        w = [exp(s - top) for s in block]
        denom = denom * alpha + fsum(w)
        num = num * alpha + fsum(a * v for a, v in zip(w, values[i : i + width]))
        m = top
        history.append(
            {
                "m": m,
                "scale": alpha,
                "local": w,
                "denom": denom,
                "num": num,
                "output": num / denom,
            }
        )
    return history


def run():
    scores = [0, log(2), log(4)]
    values = [1, 3, 5]
    weights = [exp(s) for s in scores]
    products = [a * b for a, b in zip(weights, values)]
    ref = sum(products) / sum(weights)
    sweep = [online(scores, values, i) for i in (1, 2, 3)]
    failed = online(scores, values, 2, False)
    assert all(isclose(s[-1]["output"], ref, abs_tol=1e-12, rel_tol=0) for s in sweep)
    assert isclose(ref, 27 / 7) and isclose(failed[-1]["output"], 3.4)
    assert (
        abs(online([1000 + s for s in scores], values, 2)[-1]["output"] - ref) < 1e-12
    )
    return {
        "scores": scores,
        "values": values,
        "weights": weights,
        "products": products,
        "reference": ref,
        "by_width": sweep,
        "without_rescaling": failed,
        "paper": PAPER,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
