"""One 2x2 update from fixed, balanced synthetic fruit descriptors."""

import sys, json
from pathlib import Path
import numpy as np

Y = np.array([[1.0, 1.0], [-1.0, 1.0], [1.0, -1.0], [-1.0, -1.0]])


def update(scale, a, b):
    x = Y * [scale, 1.0]
    c = x.T @ x / len(x)
    g = -Y.T @ x / len(x)
    # First step with zero momentum history and a Nesterov look-ahead.
    direction = 1.95 * g
    eig, V = np.linalg.eigh(c)
    q = eig / eig.mean() + 0.001
    U = (V * q ** (-a)) @ V.T
    R = (V * q ** (-b)) @ V.T
    R *= np.sqrt(2.0) / np.linalg.norm(R)
    L = direction @ U
    z = L / (np.linalg.norm(L) + 1e-5)
    iters = [z]
    for i in range(10):
        h = z @ z.T
        z = (3.4445 * np.eye(2) - 4.775 * h + 2.0315 * h @ h) @ z
        iters.append(z)
    w = -0.1 * z @ R
    y = x @ w.T

    def ratio(z):
        return abs(float(z[0] / z[1]))

    return dict(
        scale=scale,
        a=a,
        b=b,
        c=c.tolist(),
        x=x.tolist(),
        w=w.tolist(),
        prediction=y.tolist(),
        before=ratio(np.diag(direction)),
        inside=ratio(np.diag(L)),
        response=ratio(y[0]),
        loss=float(np.square(y - Y).sum() / 8),
    ), np.array(iters)


def main(folder):
    folder.mkdir(exist_ok=True, parents=True)
    cases, history = zip(
        *(update(s, a, b) for s in [1, 2, 4, 8] for a, b in [(0.0, 0.0), (0.5, 0.125)])
    )
    data = dict(cases=list(cases), target=Y.tolist())
    np.savez_compressed(
        folder / "measures.npz",
        iterations=history,
        input=[c["x"] for c in cases],
        target=Y,
        gram=[c["c"] for c in cases],
        weights=[c["w"] for c in cases],
        out=[c["prediction"] for c in cases],
    )
    (folder / "results.json").write_text(json.dumps(data, indent=2) + "\n", "utf8")
    for x in cases:
        print(
            x["scale"],
            x["a"],
            *(round(x[q], 5) for q in ("inside", "response", "loss")),
            np.round(x["prediction"][0], 4),
        )


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
