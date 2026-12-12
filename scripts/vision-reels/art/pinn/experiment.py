"""Reproducible heat-equation study for AI Concepts 57. CPU, float64, synthetic SI-derived units."""

import argparse
import csv
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
torch.set_default_dtype(torch.float64)
SEEDS = list(range(570, 575))
MODES = [0, 80, 40]
SAVE = [0, 10, 50, 200, 800, 2400]


def exact(x, t):
    w = math.pi * x
    return torch.sin(w) * torch.exp(-0.16 * math.pi**2 * t) + 0.36 * torch.sin(
        2 * w
    ) * torch.exp(-0.64 * math.pi**2 * t)


def model(seed):
    torch.manual_seed(seed)
    return nn.Sequential(
        nn.Linear(2, 32), nn.Tanh(), nn.Linear(32, 32), nn.Tanh(), nn.Linear(32, 1)
    )


def predict(net, p):
    x = p[:, 0:1]
    return 4 * x * (1 - x) * net(2 * p - 1)


def deriv(y, x):
    return torch.autograd.grad(y, x, torch.ones_like(y), create_graph=True)[0]


def run(seed):
    ic = torch.tensor([[i / 10, 0.0] for i in range(1, 10)])
    obs = torch.tensor([[i / 10, j / 20] for j in (2, 4, 6) for i in (2, 5, 8)])
    points = torch.cat([ic, obs])
    target = exact(points[:, 0:1], points[:, 1:2])
    coords = torch.quasirandom.SobolEngine(2, scramble=True, seed=57).draw(
        256, dtype=torch.float64
    )
    x = torch.linspace(0, 1, 101)
    t = torch.linspace(0, 1, 101)
    xx, tt = torch.meshgrid(x, t, indexing="xy")
    mesh = torch.stack((xx.flatten(), tt.flatten()), 1)
    ref = 20 + 50 * exact(xx, tt)
    result = []
    files = {}
    for alpha in MODES:
        net = model(seed)
        opt = torch.optim.Adam(net.parameters(), lr=0.005)
        history = []
        snapshots = []
        for step in range(2401):
            if step in SAVE:
                with torch.no_grad():
                    grid = 20 + 50 * predict(net, mesh).reshape_as(ref)
                    snapshots.append(grid.numpy())
            if step == 2400:
                break
            if step in (1400, 2100):
                opt.param_groups[0]["lr"] *= 0.2
            obs_loss = (predict(net, points) - target).square().mean()
            loss = obs_loss
            reg = None
            if alpha:
                p = coords.clone().requires_grad_()
                d = deriv(predict(net, p), p)
                dxx = deriv(d[:, 0:1], p)[:, 0:1]
                residual = d[:, 1:2] - (alpha * 20 / 100**2) * dxx
                reg = residual.square().mean()
                loss = loss + 0.1 * reg
            if step % 10 == 0:
                history.append([step, obs_loss.item(), reg.item() if alpha else 0])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        with torch.no_grad():
            fit_err = 50 * (predict(net, points) - target)
            err = grid[31:, 1:-1] - ref[31:, 1:-1]
            metrics = {
                "seed": seed,
                "alpha_mm2_s": alpha if alpha else "none",
                "observed_MAE_C": float(fit_err.abs().mean()),
                "future_MAE_C": float(err.abs().mean()),
                "future_RMSE_C": float(err.square().mean().sqrt()),
                "center_20s_C": float(grid[100, 50]),
            }
            print(metrics, flush=True)
            result.append(metrics)
            files[f"pred_{seed}_{alpha}"] = grid.numpy()
            if seed == 570:
                files[f"history_{alpha}"] = np.array(history)
                files[f"steps_{alpha}"] = np.array(snapshots)
                for k, v in net.state_dict().items():
                    files[f"net_{alpha}_{k}"] = v.numpy()
    if seed == 570:
        files.update(
            x=x.numpy() * 100,
            t=t.numpy() * 20,
            reference=ref.numpy(),
            checks=coords.numpy() * [100, 20],
            observations=torch.cat(
                (points * torch.tensor([100, 20]), 20 + 50 * target), 1
            ).numpy(),
            steps=SAVE,
        )
    return result, files


def main(path, jobs):
    path.mkdir(exist_ok=True, parents=True)
    metrics = []
    arrays = {}
    with ProcessPoolExecutor(jobs) as pool:
        for r, d in pool.map(run, SEEDS):
            metrics.extend(r)
            arrays.update(d)
    np.savez_compressed(path / "data.npz", **arrays)
    with (path / "scores.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics[0]))
        w.writeheader()
        w.writerows(metrics)
    np.savetxt(
        path / "observations.csv",
        arrays["observations"],
        delimiter=",",
        header="x_mm,t_s,T_C",
        comments="",
        fmt="%.9g",
    )
    means = (
        np.array([[r[k] for k in list(r)[2:]] for r in metrics])
        .reshape(5, 3, 4)
        .mean(0)
    )
    print("Mean metrics", means, flush=True)
    report = {
        "methods": ["data", "alpha80", "alpha40"],
        "mean_metrics": means.tolist(),
        "center_true": float(arrays["reference"][-1, 50]),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "seeds": SEEDS,
        "rows": metrics,
    }
    (path / "summary.json").write_text(json.dumps(report, indent=2) + "\n", "utf8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    cli.add_argument("--jobs", type=int, default=5)
    args = cli.parse_args()
    main(args.directory, args.jobs)
