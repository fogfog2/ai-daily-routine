"""Weight-space learning on area-matched synthetic apertures. Run with Python, NumPy and PyTorch.
Usage: python experiment.py OUTPUT_DIRECTORY
All signed distances are in mm in a 40 mm square; this is not a manufacturing test.
"""

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import torch
from torch import nn

WIDTH = 24
N = 600
TEST = 480
FIRST = 481
D = "cuda" if torch.cuda.is_available() else "cpu"
torch.set_num_threads(4)
torch.backends.cuda.matmul.allow_tf32 = False


def geometry():
    rng = np.random.default_rng(56126)
    g = []
    for i in range(N // 2):
        radius = rng.uniform(8.5, 11.0)
        cx, cy = rng.uniform(-1.5, 1.5, 2)
        direction = rng.uniform(-math.pi / 2, math.pi / 2)
        aspect = rng.uniform(1.5, 2.3)
        for ratio in (1, aspect):
            r = radius * math.sqrt(math.pi / (math.pi + 4 * (ratio - 1)))
            h = (ratio - 1) * r
            assert abs(math.pi * r**2 + 4 * h * r - math.pi * radius**2) < 1e-8
            g.append([cx, cy, math.cos(direction), math.sin(direction), h, r])
    return torch.tensor(g, device=D, dtype=torch.float32)


def sdf(x, g):
    cx, cy, c, s, h, r = [v[:, None] for v in g.unbind(1)]
    xx = x[:, :, 0] * 20 - cx
    yy = x[:, :, 1] * 20 - cy
    return (
        torch.sqrt(((xx * c + yy * s).abs() - h).relu() ** 2 + (yy * c - xx * s) ** 2)
        - r
    )


def eval_shape(x, z, b):
    # [incoming x, incoming y, hidden bias, outgoing weight] for every neuron.
    return (torch.bmm(x, z[:, :, :2].transpose(1, 2)) + z[:, None, :, 2]).relu().bmm(
        z[:, :, 3:]
    ).squeeze(-1) + b


def fit(g):
    torch.manual_seed(9001)
    z = nn.Parameter(
        torch.randn(N, WIDTH, 4, device=D)
        * torch.tensor([0.65, 0.65, 0.24, 0.18], device=D)
    )
    b = nn.Parameter(torch.zeros(N, 1, device=D))
    opt = torch.optim.Adam([z, b], lr=0.023)
    snaps = {}
    for step in range(1401):
        if step in [0, 10, 50, 200, 700, 1400]:
            snaps[str(step)] = (
                torch.cat([z[FIRST].detach().flatten(), b[FIRST].detach()])
                .cpu()
                .numpy()
                .copy()
            )
        if step == 1400:
            break
        if step in [850, 1200]:
            for group in opt.param_groups:
                group["lr"] *= 0.25
        x = torch.rand(N, 384, 2, device=D) * 2 - 1
        loss = (eval_shape(x, z, b) - sdf(x, g) / 20).square().mean(1).sum()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    return z.detach(), b.detach(), snaps


class Reader(nn.Module):
    def __init__(self, pooled):
        super().__init__()
        self.phi = (
            nn.Sequential(nn.Linear(4, 64), nn.SiLU(), nn.Linear(64, 64), nn.SiLU())
            if pooled
            else None
        )
        self.head = nn.Sequential(
            nn.Linear(65 if pooled else 97, 32 if pooled else 64),
            nn.SiLU(),
            nn.Linear(32 if pooled else 64, 1),
        )

    def forward(self, z, b):
        features = self.phi(z).mean(1) if self.phi is not None else z.flatten(1)
        return self.head(torch.cat([features, b], 1)).squeeze(-1)


def train_readers(z, b, y, work):
    summaries = []
    mu = z[:400].mean((0, 1))
    sd = z[:400].std((0, 1))
    bmu, bsd = b[:400].mean(), b[:400].std()
    z = (z - mu) / sd
    b = (b - bmu) / bsd
    g = torch.Generator().manual_seed(812)
    shuffled = torch.stack(
        [torch.rand(120, WIDTH, generator=g).argsort(1) for _ in range(20)]
    ).to(D)
    perm = z[TEST:][torch.arange(120, device=D)[None, :, None], shuffled].flatten(0, 1)
    for pooled in (False, True):
        for seed in range(5):
            torch.manual_seed(270 + seed)
            net = Reader(pooled).to(D)
            opt = torch.optim.AdamW(net.parameters(), lr=0.006)
            best = float("inf")
            for epoch in range(1, 401):
                opt.zero_grad(set_to_none=True)
                loss = nn.functional.binary_cross_entropy_with_logits(
                    net(z[:400], b[:400]), y[:400]
                )
                loss.backward()
                opt.step()
                if epoch % 10 == 0:
                    with torch.no_grad():
                        valid = nn.functional.binary_cross_entropy_with_logits(
                            net(z[400:TEST], b[400:TEST]), y[400:TEST]
                        ).item()
                    if valid < best:
                        best = valid
                        state = {
                            k: v.detach().clone() for k, v in net.state_dict().items()
                        }
                        best_epoch = epoch
            net.load_state_dict(state)
            with torch.no_grad():
                probs = net(z[TEST:], b[TEST:]).sigmoid()
                after = net(perm, b[TEST:].repeat(20, 1)).view(20, 120).sigmoid()
                pred = probs >= 0.5
                labels = y[TEST:].bool()
                rec = {
                    "reader": "set" if pooled else "flat",
                    "seed": 270 + seed,
                    "epoch": best_epoch,
                    "correct": int((pred == labels).sum()),
                    "circle_correct": int((~pred & ~labels).sum()),
                    "slot_correct": int((pred & labels).sum()),
                    "flips": int(((after >= 0.5) != pred).sum()),
                    "max_delta": float((probs - after).abs().max()),
                    "params": sum(p.numel() for p in net.parameters()),
                }
                summaries.append(rec)
                print(rec, flush=True)
                if pooled and not seed:
                    np.savez(
                        work / "reader.npz",
                        **{k: v.cpu().numpy() for k, v in state.items()},
                        mu=mu.cpu(),
                        sd=sd.cpu(),
                        bmu=bmu.cpu(),
                        bsd=bsd.cpu(),
                        probs=probs.cpu(),
                    )
    return summaries


def main(work):
    work.mkdir(exist_ok=True, parents=True)
    g = geometry()
    z, b, history = fit(g)
    y = torch.arange(N, device=D).remainder(2).float()
    idx = (
        torch.rand(WIDTH, generator=torch.Generator().manual_seed(383)).argsort().to(D)
    )
    xx = torch.linspace(-1, 1, 101, device=D)
    ygrid, xgrid = torch.meshgrid(xx.flip(0), xx, indexing="ij")
    xy = torch.stack([xgrid, ygrid], -1).reshape(1, -1, 2)
    diffs = []
    for start in range(0, N, 20):
        sub = slice(start, start + 20)
        gt = sdf(xy, g[sub])
        x = xy.expand(20, -1, -1)
        p = 20 * eval_shape(x, z[sub], b[sub])
        q = 20 * eval_shape(x, z[sub][:, idx], b[sub])
        bad = z[sub].clone()
        bad[:, :, 3] = bad[:, idx, 3]
        broken = 20 * eval_shape(x, bad, b[sub])
        diffs.append(
            torch.stack(
                [
                    (gt - p).abs().mean(1),
                    (p - q).abs().amax(1),
                    (p - broken).abs().mean(1),
                    ((gt <= 0) & (p <= 0)).sum(1) / ((gt <= 0) | (p <= 0)).sum(1),
                ],
                dim=1,
            )
        )
    stats = torch.cat(diffs).cpu().numpy()
    print(
        "Field metrics",
        stats[TEST:].mean(0),
        stats[FIRST],
        stats[TEST:, 1].max(),
        flush=True,
    )
    np.savez(
        work / "weights.npz",
        z=z.cpu(),
        b=b.cpu(),
        geometry=g.cpu(),
        perm=idx.cpu(),
        field=stats,
        **history,
    )
    summary = train_readers(z, b, y, work)
    with (work / "readers.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=summary[0].keys())
        w.writeheader()
        w.writerows(summary)
    with (work / "fields.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "split",
                "shape",
                "cx_mm",
                "cy_mm",
                "cos",
                "sin",
                "half_straight_mm",
                "radius_mm",
                "MAE_mm",
                "permuted_max_abs_mm",
                "broken_MAE_vs_original_mm",
                "IoU",
            ]
        )
        for j, (geo, res) in enumerate(zip(g.cpu().numpy(), stats)):
            w.writerow(
                [
                    j,
                    "train" if j < 400 else "validation" if j < 480 else "test",
                    "slot" if j % 2 else "circle",
                    *geo,
                    *res,
                ]
            )
    metrics = {
        "torch": torch.__version__,
        "device": D,
        "width": WIDTH,
        "case": FIRST,
        "case_geometry": g[FIRST].tolist(),
        "case_metrics": stats[FIRST].tolist(),
        "case_pair": g[FIRST - 1].tolist(),
        "test_mean": stats[TEST:].mean(0).tolist(),
        "test_perm_max_mm": float(stats[TEST:, 1].max()),
        "readers": summary,
    }
    (work / "summary.json").write_text(json.dumps(metrics, indent=2), "utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    main(p.parse_args().output)
