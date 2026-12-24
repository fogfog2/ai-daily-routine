"""Deterministic one-neuron inspection model. Work in integer tenths."""

import json
from pathlib import Path

OFFSETS = [0, 4, 8, 10, 12, 16]
LIGHTS = [1, 0, -1]


def evaluate(weight, threshold, drift=0):
    rows = []
    for light in LIGHTS:
        for offset in OFFSETS:
            reading = offset + drift
            score = reading + weight * light
            reject, truth = score >= threshold, offset >= 10
            rows.append(
                {
                    "light": light,
                    "offset": offset / 10,
                    "reading": reading / 10,
                    "score": score / 10,
                    "reject": reject,
                    "truth": truth,
                    "error": ("ok" if reject == truth else "fp" if reject else "fn"),
                }
            )
    return {
        "weight": weight / 10,
        "threshold": threshold / 10,
        "drift": drift / 10,
        "rows": rows,
        "fp": sum(r["error"] == "fp" for r in rows),
        "fn": sum(r["error"] == "fn" for r in rows),
    }


def generate():
    return {
        name: evaluate(*args)
        for name, args in [
            ("base", (4, 10)),
            ("threshold", (4, 14)),
            ("patch", (0, 10)),
            ("drift", (0, 10, -2)),
        ]
    }


if __name__ == "__main__":
    results = generate()
    print({k: (v["fp"], v["fn"]) for k, v in results.items()})
    Path("values.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf8"
    )
