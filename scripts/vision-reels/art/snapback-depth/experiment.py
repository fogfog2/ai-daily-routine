"""Eight samples across two planes. All distances are centimetres."""

import json
import sys
from pathlib import Path

import numpy as np


def measure(folder):
    folder.mkdir(parents=True, exist_ok=True)
    truth = np.repeat([40, 80], 4)
    kernel = np.array([1, 2, 4, 2, 1])
    patches = np.lib.stride_tricks.sliding_window_view(np.pad(truth, 2, mode="edge"), 5)
    blurred = (patches @ kernel) / kernel.sum()
    cases = []

    def log(offset, prediction):
        delta = np.abs(truth - prediction)
        cases.append(
            dict(
                offset=offset,
                depth=prediction.tolist(),
                absolute=delta.tolist(),
                mae=float(delta.mean()),
                total=int(delta.sum()),
                floating=int(
                    ((prediction > truth.min()) & (prediction < truth.max())).sum()
                ),
            )
        )

    log(None, blurred)
    for offset in range(-2, 3):
        mask = np.arange(len(truth)) < 4 + offset
        log(offset, np.where(mask, blurred[0], blurred[-1]))
    report = dict(
        truth=truth.tolist(),
        kernel=kernel.tolist(),
        focus=3,
        unit="cm",
        nearWeight=int(kernel[patches[3] == truth[0]].sum()) * 10,
        cases=cases,
    )
    np.savez_compressed(
        folder / "measures.npz",
        truth=truth,
        neighborhoods=patches,
        weights=kernel / kernel.sum(),
        predictions=[c["depth"] for c in cases],
        errors=[c["absolute"] for c in cases],
    )
    (folder / "results.json").write_text(json.dumps(report, indent=2) + "\n", "utf-8")
    for case in cases:
        print(case["offset"], case["depth"], case["floating"], case["mae"])


if __name__ == "__main__":
    measure(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
