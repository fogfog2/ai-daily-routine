"""Controlled synthetic thermal-field experiments. CPU only, no downloads."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
N = 256
XY = torch.cartesian_prod(torch.arange(5.0, 90, 10), torch.arange(5.0, 90, 10)).flip(1)


def heat(center):
    return torch.exp(-((XY[None] - center[:, None]) ** 2).sum(-1) / (2 * 11**2))


def rmse(x, y):
    return float((x - y).square().mean().sqrt() * 20)


def graph():
    centers = 25 + 40 * torch.rand(2048 + N, 2)
    target = heat(centers)
    observed = target + 0.15 * torch.randn_like(target)
    edges = (torch.cdist(XY, XY, p=1) == 10).float()
    average = edges / edges.sum(1, keepdim=True)
    # One learnable mixing coefficient. Train on the first 2048 fields only.
    delta = (observed @ average.T - observed)[:2048]
    weight = (((target - observed)[:2048] * delta).sum() / delta.square().sum()).clamp(
        0, 1
    )
    xs = [observed[-N:]]
    for _ in range(32):
        xs.append(torch.lerp(xs[-1], xs[-1] @ average.T, weight))
    scores = [rmse(x, target[-N:]) for x in xs]
    peaks = [float(x.max(1).values.mean() * 20 + 20) for x in xs]
    return (
        {
            "scores": scores,
            "peaks": peaks,
            "weight": float(weight),
            "true_peak": float(target[-N:].max(1).values.mean() * 20 + 20),
        },
        {
            "centers": centers,
            "target": target,
            "observed": observed,
            "adjacency": edges,
            "neighbor": observed[-N:] @ average.T,
            "states": torch.stack(xs),
            "weight": weight,
        },
    )


def vae():
    centers = 25 + 40 * torch.rand(2048 + N, 2)
    train = heat(centers[:2048])
    test = centers[-N:]
    off = torch.tensor([20.0, 0.0])
    cases = torch.stack([heat(test), torch.maximum(heat(test - off), heat(test + off))])
    enc = nn.Sequential(
        nn.Linear(81, 96), nn.SiLU(), nn.Linear(96, 64), nn.SiLU(), nn.Linear(64, 4)
    )
    dec = nn.Sequential(
        nn.Linear(2, 64),
        nn.SiLU(),
        nn.Linear(64, 96),
        nn.SiLU(),
        nn.Linear(96, 81),
        nn.Sigmoid(),
    )
    model = nn.ModuleList([enc, dec])
    opt = torch.optim.Adam(model.parameters(), lr=0.003)
    history = []
    for step in range(3500):
        x = train[torch.randint(len(train), (128,))]
        mu, lv = enc(x).chunk(2, -1)
        z = mu + (lv * 0.5).exp() * torch.randn_like(mu)
        recon = (x - dec(z)).square().sum(-1).mean()
        kl = 0.5 * (mu.square() + lv.exp() - lv - 1).sum(-1).mean()
        loss = recon + 0.015 * kl
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step % 25 == 0 or step == 3499:
            history.append([step + 1, recon.item(), kl.item()])
    with torch.no_grad():
        mu, lv = enc(cases).chunk(2, -1)
        std = (lv * 0.5).exp()
        pred = dec(mu)
        baseline = train.mean(0)
        scores = [rmse(a, b) for a, b in zip(pred, cases)]
        base = [rmse(a, baseline) for a in cases]
        samples = mu[0, 0] + std[0, 0] * torch.randn(48, 2)
        return (
            {"scores": scores, "base": base},
            dict(
                centers=centers,
                train=train,
                baseline=baseline,
                target=cases,
                mu=mu,
                std=std,
                states=pred,
                samples=samples,
                decoded=dec(samples),
                loss=torch.tensor(history),
                **model.state_dict(),
            ),
        )


def diffusion():
    centers = torch.cartesian_prod(
        torch.arange(25.0, 70, 10), torch.arange(25.0, 70, 10)
    )
    bank = heat(centers)
    T = 64
    curve = torch.cos((torch.arange(T + 1) / T + 0.008) / 1.008 * torch.pi / 2).square()
    beta = (1 - curve[1:] / curve[:-1]).clamp(max=0.999)
    alpha = 1 - beta
    bar = torch.cat([torch.ones(1), alpha.cumprod(0)])
    angles = torch.arange(T + 1)[:, None] * torch.exp(-torch.arange(16) * 0.35)
    time = torch.cat([angles.sin(), angles.cos()], 1)
    net = nn.Sequential(
        nn.Linear(81 + 32, 192),
        nn.SiLU(),
        nn.Linear(192, 192),
        nn.SiLU(),
        nn.Linear(192, 192),
        nn.SiLU(),
        nn.Linear(192, 81),
    )
    opt = torch.optim.AdamW(net.parameters(), lr=0.002)
    history = []
    for step in range(6000):
        if step == 5000:
            opt.param_groups[0]["lr"] = 0.0004
        x = bank[torch.randint(25, (128,))] * 2 - 1
        t = torch.randint(1, T + 1, (128,))
        eps = torch.randn_like(x)
        a = bar[t, None]
        noisy = a.sqrt() * x + (1 - a).sqrt() * eps
        pred = net(torch.cat([noisy, time[t]], 1))
        loss = (eps - pred).square().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step % 25 == 0 or step == 5999:
            history.append([step + 1, loss.item()])
    with torch.no_grad():
        draws = torch.randn(T + 1, N, 81)
        x = draws[T].repeat(2, 1, 1)
        states, noise_preds = [x], []
        for i in range(T, 0, -1):
            # All stochastic draws and coefficients match. Only the time input differs.
            ts = time[[i, T + 1 - i]][:, None, :].expand(2, N, -1)
            eps = net(torch.cat([x, ts], -1))
            a, b = bar[i], bar[i - 1]
            clean = ((x - (1 - a).sqrt() * eps) / a.sqrt()).clamp(-1, 1)
            mean = (
                b.sqrt() * beta[i - 1] * clean + alpha[i - 1].sqrt() * (1 - b) * x
            ) / (1 - a)
            x = mean + (beta[i - 1] * (1 - b) / (1 - a)).sqrt() * draws[i - 1]
            states.append(x)
            noise_preds.append(eps)
        out = (x + 1) * 0.5
        dist = ((out[:, :, None] - bank).square().mean(-1)).sqrt() * 20
        nearest, ids = dist.min(-1)
        forward = [2 * bank[13] - 1]
        for a, b in zip(alpha, beta):
            forward.append(a.sqrt() * forward[-1] + b.sqrt() * torch.randn(81))
        return (
            {
                "scores": nearest.mean(1).tolist(),
                "counts": [v.bincount(minlength=25).tolist() for v in ids],
            },
            dict(
                centers=centers,
                bank=bank,
                beta=beta,
                draws=draws,
                eps=torch.stack(noise_preds),
                forward=(torch.stack(forward) + 1) * 0.5,
                states=(torch.stack(states) + 1) * 0.5,
                nearest=nearest,
                ids=ids,
                loss=torch.tensor(history),
                **net.state_dict(),
            ),
        )


def run(n, folder):
    folder.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(n)
    summary, data = {68: graph, 69: vae, 70: diffusion}[n]()
    summary.update(seed=n, n=N, torch=torch.__version__.split("+")[0])
    np.savez_compressed(
        folder / "data.npz", xy=XY.numpy(), **{k: v.numpy() for k, v in data.items()}
    )
    (folder / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8"
    )
    print(n, summary, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("episode", type=int, choices=(68, 69, 70))
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    run(args.episode, args.folder)
