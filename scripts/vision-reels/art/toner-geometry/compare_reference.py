"""Cross-check optional PyTorch reference files from the pinned author release."""

from pathlib import Path
import hashlib, sys, json
import numpy as np
from experiment import Y, update


def check(folder, out):
    for path, digest in [
        (
            "linalg.py",
            "27ccd480e93674b84587fd827b39f8fe5e194965c5115db5f9b06f356e24be99",
        ),
        (
            "reference.py",
            "d2108ef372d06e599b13575abb3a6e3195d3cdae6c6cf029f6035ec77cb75923",
        ),
    ]:
        assert (
            hashlib.sha256((folder / "toner" / path).read_bytes()).hexdigest() == digest
        )
    sys.path.insert(0, str(folder))
    import torch
    from toner.reference import MuonT

    report = []
    for s in [1, 2, 4, 8]:
        for a, b in [(0.0, 0.0), (0.5, 0.125)]:
            ref, _ = update(s, a, b)
            X = torch.tensor(ref["x"], dtype=torch.float32)
            P = torch.nn.Parameter(torch.zeros((2, 2)))
            opt = MuonT(
                [P],
                lr=0.1,
                weight_decay=0.0,
                inner_strength=a,
                outer_strength=b,
                statistic_momentum=0.95,
                ns_mode="f32",
                momentum=0.95,
                nesterov=True,
                damping=0.001,
                ns_steps=10,
                ns_eps=1e-5,
            )
            loss = ((X @ P.T - torch.tensor(Y, dtype=torch.float32)) ** 2).sum() / 8
            loss.backward()
            opt.update_statistics({P: X.T @ X / 4})
            opt.step()
            diff = float(np.max(np.abs(P.detach().numpy() - np.array(ref["w"]))))
            assert diff < 1e-4, diff
            report.append(
                dict(
                    scale=s, inner=a, outer=b, weight=P.detach().tolist(), max_abs=diff
                )
            )
    print(len(report), max(v["max_abs"] for v in report))
    out.write_text(
        json.dumps(
            dict(
                commit="90a2a6775c89aee0ccd71b8cc446788fab6853ac",
                torch=str(torch.__version__),
                results=report,
            ),
            indent=2,
        )
        + "\n",
        "utf8",
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
