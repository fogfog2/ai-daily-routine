"""Independent, synthetic experiments 58–67. Run python experiment.py 58 output/58."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import sklearn
import torch
from scipy.linalg import solve
from scipy.stats import rankdata
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import adjusted_rand_score
from sklearn.tree import DecisionTreeRegressor
from threadpoolctl import threadpool_limits
from torch import nn

torch.set_num_threads(1)
torch.set_default_dtype(torch.float64)


def rmse(y, r):
    return np.sqrt(np.mean((np.asarray(y) - r) ** 2, axis=-1))


def mae(y, r):
    return np.mean(abs(np.asarray(y) - r), axis=-1)


def collect(x, r, models, metrics, obs=None, **extras):
    a = {
        "x": x,
        "ref": r,
        "y": np.array(models),
        "scores": np.asarray(metrics),
        "obs": np.zeros((0, 2)) if obs is None else obs,
    }
    a.update(extras)
    return {k: np.asarray(v) for k, v in a.items()}


def kalman(rng):
    t = np.linspace(0, 8, 161)
    x = 12 * np.sin(1.2 * t) + 3 * np.sin(2.4 * t)
    z = x + rng.normal(0, 1.5, len(t))

    def track(q):
        F = np.array([[1, 0.05], [0, 1]])
        g = np.array([0.05**2 / 2, 0.05])
        P = np.diag([4.0, 400.0])
        state = np.array([0.0, 0.0])
        states = []
        for m in z:
            pred = F @ state
            cov = F @ P @ F.T + q**2 * np.outer(g, g)
            k = cov[:, 0] / (cov[0, 0] + 1.5**2)
            state = pred + k * (m - pred[0])
            P = cov - np.outer(k, cov[0])
            states.append([*state, pred[0], k[0], k[1]])
        return np.array(states)

    slow = track(1)
    fast = track(50)
    y = [z, slow[:, 0], fast[:, 0]]
    return collect(t, x, y, rmse(y, x), np.c_[t, z], slow=slow, fast=fast)


def gp(rng):
    x = np.linspace(0, 100, 201)

    def truth(s):
        return 8 * np.sin(s * 0.092) + 2.7 * np.cos(s * 0.17) - 2 * np.cos(0.052 * s)

    r = truth(x)
    a = np.array([0.0, 6, 13, 19, 24, 31, 40, 63, 70, 76, 84, 94, 100])
    z = truth(a) + rng.normal(0, 0.6, len(a))
    out = []
    sd = []
    kernels = []
    for ell in (4, 15, 60):

        def kern(p, q, ell=ell):
            return 64 * np.exp(-0.5 * ((p[:, None] - q[None, :]) / ell) ** 2)

        K = kern(a, a) + 0.36 * np.eye(len(a))
        B = kern(x, a)
        kernels.append(K)
        out.append(B @ solve(K, z, assume_a="pos"))
        sd.append(
            np.sqrt(
                np.maximum(0, 64 - np.sum(B * solve(K, B.T, assume_a="pos").T, axis=1))
            )
        )
    test = ~np.isin(x, a)
    return collect(
        x,
        r,
        out,
        rmse(np.array(out)[:, test], r[test]),
        np.c_[a, z],
        sd=sd,
        kernels=kernels,
        mask=test,
    )


def fourier(rng):
    x = torch.linspace(0, 1, 241)
    r = (
        6 * torch.sin(2 * torch.pi * x)
        + 2 * torch.cos(4 * torch.pi * x)
        + 2.4 * torch.sin(20 * torch.pi * x)
    )
    tr = torch.arange(0, 241, 4)
    test = torch.ones(len(x), dtype=torch.bool)
    test[tr] = False
    z = r[tr] + torch.tensor(rng.normal(0, 0.12, len(tr)))
    result = []
    inter = []
    loss = []
    networks = {}
    for j, n in enumerate([[], [1, 2], [1, 2, 9, 10]]):
        phi = torch.zeros(len(x), 9)
        phi[:, 0] = x * 2 - 1
        for m, k in enumerate(n):
            phi[:, 1 + 2 * m] = torch.sin(2 * torch.pi * k * x)
            phi[:, 2 + 2 * m] = torch.cos(2 * torch.pi * k * x)
        torch.manual_seed(60)
        net = nn.Sequential(
            nn.Linear(9, 32), nn.Tanh(), nn.Linear(32, 32), nn.Tanh(), nn.Linear(32, 1)
        )
        opt = torch.optim.Adam(net.parameters(), lr=0.006)
        snapshots = []
        history = []
        for step in range(1201):
            pred = net(phi).flatten() * 8
            err = (pred[tr] - z).square().mean()
            if step in (0, 10, 50, 200, 600, 1200):
                snapshots.append(pred.detach().numpy())
            if step == 1200:
                break
            if step % 10 == 0:
                history.append(err.item())
            opt.zero_grad()
            err.backward()
            opt.step()
        result.append(snapshots[-1])
        inter.append(snapshots)
        loss.append(history)
        for key, v in net.state_dict().items():
            networks[f"net{j}_{key}"] = v.numpy()
    return collect(
        x.numpy() * 100,
        r.numpy(),
        result,
        rmse(np.array(result)[:, test.numpy()], r.numpy()[test.numpy()]),
        np.c_[x[tr].numpy() * 100, z.numpy()],
        steps=inter,
        loss=loss,
        mask=test.numpy(),
        **networks,
    )


def pca(rng):
    x = np.linspace(0, 1, 65)
    coef = rng.normal(size=(240, 2)) * [1.1, 0.62]
    clean = coef @ np.sin(np.pi * np.outer([1, 2], x))
    noisy = clean + rng.normal(0, 0.27, clean.shape)
    center = noisy[:160].mean(0)
    _, s, v = np.linalg.svd(noisy[:160] - center, full_matrices=False)
    y = []
    for n in (1, 2, 16):
        y.append((noisy[160:] - center) @ v[:n].T @ v[:n] + center)
    y = np.array(y)
    err = np.sqrt(np.mean((y - clean[160:]) ** 2, axis=(1, 2)))
    return collect(
        x * 1000,
        clean[160],
        y[:, 0],
        err,
        np.c_[x * 1000, noisy[160]],
        clean=clean,
        noisy=noisy,
        axes=v,
        energy=s**2 / s.dot(s),
        all_preds=y,
    )


def groups(rng):
    labels = np.repeat(np.arange(3), 60)
    rpm = rng.normal(np.array([900, 910, 1720])[labels], 85)
    current = rng.normal(np.array([1.0, 3.6, 2.3])[labels], 0.18)
    points = np.c_[rpm, current]
    data = (points - points.mean(0)) / points.std(0)
    assignments = []
    scores = []
    centers = []
    changes = []
    for j, (p, k) in enumerate([(points, 3), (data, 3), (data, 4)]):
        fit = KMeans(n_clusters=k, n_init=20, random_state=62).fit(p)
        assignments.append(fit.labels_)
        scores.append(adjusted_rand_score(labels, fit.labels_))
        c = fit.cluster_centers_
        centers.append(c if j == 0 else c * points.std(0) + points.mean(0))
        changes.append(fit.inertia_)
    return collect(
        rpm,
        current,
        assignments,
        scores,
        labels=labels,
        centers0=centers[0],
        centers1=centers[1],
        centers2=centers[2],
        inertia=changes,
    )


def motor(speed, load):
    return (
        18
        + speed * 0.012
        + speed**2 * 0.000006
        + speed * load * 0.00095
        + 14 * (speed > 1540)
    )


def power(rng):
    x = np.linspace(600, 2400, 181)
    a = rng.uniform(600, 2000, 180)
    z = motor(a, 60) + rng.normal(0, 4, len(a))
    ref = motor(x, 60)
    models = [
        LinearRegression(),
        DecisionTreeRegressor(random_state=63),
        RandomForestRegressor(n_estimators=100, random_state=63),
    ]
    pred = []
    for net in models:
        net.fit(a[:, None], z)
        pred.append(net.predict(x[:, None]))
    pred = np.array(pred)
    mask = x <= 2000
    trees = [t.predict(x[:, None]) for t in models[-1].estimators_]
    return collect(
        x,
        ref,
        pred,
        mae(pred[:, mask], ref[mask]),
        np.c_[a, z],
        trees=trees,
        extrapolation=mae(pred[:, ~mask], ref[~mask]),
        mask=mask,
    )


def isolation(rng):
    def generate(n):
        a = rng.uniform(700, 1900, n)
        return np.c_[a, 0.0019 * a + rng.normal(0, 0.12, n)]

    train = generate(500)
    test = generate(200)
    test[-20:, 0] = rng.uniform(1040, 1510, 20)
    test[-20:, 1] = 0.0019 * test[-20:, 0] + rng.choice([-1, 1], 20) * rng.uniform(
        0.7, 1.0, 20
    )
    target = np.arange(200) >= 180
    rank = []
    scores = []
    depth = []
    for indices in ([0], [1], [0, 1]):
        f = IsolationForest(n_estimators=160, max_samples=128, random_state=64).fit(
            train[:, indices]
        )
        anomaly = -f.score_samples(test[:, indices])
        ranks = rankdata(-anomaly, method="ordinal")
        rank.append(ranks)
        scores.append(int(np.sum((ranks <= 20) & target)))
        depth.append(anomaly)
    return collect(
        test[:, 0], test[:, 1], rank, scores, train=train, labels=target, anomaly=depth
    )


def oscillator(rng):
    t = torch.linspace(0, 6, 301)
    w = math.sqrt(9 - 0.4**2)

    def trajectory(t):
        a = torch.exp(-0.4 * t)
        return torch.stack(
            [
                a * (torch.cos(w * t) + 0.4 / w * torch.sin(w * t)),
                a * (-9 / w * torch.sin(w * t)),
            ],
            -1,
        )

    full = trajectory(t)
    idx = torch.arange(0, 101, 5)
    data = full[idx]
    net = nn.Linear(2, 1, bias=False)
    nn.init.zeros_(net.weight)

    def rhs(u):
        return torch.cat((u[..., 1:], net(u)), -1)

    def step(u, h, rk):
        k = rhs(u)
        if not rk:
            return u + h * k
        b = rhs(u + h * k / 2)
        c = rhs(u + h * b / 2)
        d = rhs(u + h * c)
        return u + h * (k + 2 * b + 2 * c + d) / 6

    opt = torch.optim.LBFGS(
        net.parameters(),
        max_iter=150,
        tolerance_change=1e-14,
        line_search_fn="strong_wolfe",
    )
    history = []

    def closure():
        opt.zero_grad()
        loss = (step(data[:-1], 0.1, True) - data[1:]).square().mean()
        history.append([loss.item(), *net.weight.detach().numpy().ravel()])
        loss.backward()
        return loss

    opt.step(closure)
    pred = []
    with torch.no_grad():
        for h, rk in [(0.1, False), (0.02, False), (0.1, True)]:
            state = data[0]
            out = [state[0].item()]
            for _ in range(round(6 / h)):
                state = step(state, h, rk)
                out.append(state[0].item())
            pred.append(10 * np.interp(t.numpy(), np.linspace(0, 6, len(out)), out))
    pred = np.array(pred)
    truth = 10 * full.numpy()[:, 0]
    mask = np.arange(len(t)) % 5 == 0
    mask[:101] = False
    return collect(
        t.numpy(),
        truth,
        pred,
        mae(pred[:, mask], truth[mask]),
        np.c_[t[idx].numpy(), truth[idx]],
        history=history,
        states=full.numpy(),
        mask=mask,
    )


def operator(rng):
    # EI=100 N m², L=1 m, simply supported. Three sine modes of distributed load.
    x = np.linspace(0, 1, 101)
    k = np.arange(1, 4) * np.pi
    weights = rng.uniform([12, -11, -7], [26, 11, 7], (480, 3))
    basis = np.sin(np.outer(k, x))
    loads = weights @ basis
    disp = (weights / (k**4 * 100)) @ basis * 1000
    pred = []
    features = {}
    scores = []
    for n in [1, 2, 7]:
        sensor = np.arange(1, n + 1) / (n + 1)
        u = torch.tensor(weights @ np.sin(np.outer(k, sensor)) / 25)
        torch.manual_seed(66)
        branch = nn.Linear(n, 12, bias=False)
        trunk = nn.Sequential(nn.Linear(1, 32), nn.Tanh(), nn.Linear(32, 12))
        coord = torch.tensor(2 * x - 1)[:, None]
        target = torch.tensor(disp[:400])
        opt = torch.optim.Adam([*trunk.parameters(), *branch.parameters()], lr=0.007)
        for step in range(1600):
            if step == 1200:
                opt.param_groups[0]["lr"] *= 0.15
            out = branch(u[:400]) @ trunk(coord).T
            loss = (target - out).square().mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            b = branch(u[400:]).numpy()
            tr = trunk(coord).numpy()
        values = b @ tr.T
        features[f"branch{n}"] = b
        features[f"trunk{n}"] = tr
        features[f"input{n}"] = u.numpy() * 25
        pred.append(values)
        scores.append(np.mean(abs(values - disp[400:])))
    return collect(
        1000 * x,
        disp[400],
        np.array(pred)[:, 0],
        scores,
        loads=loads,
        coefficients=weights,
        disp=disp,
        all_preds=pred,
        **features,
    )


def conformal(rng):
    def sample(n):
        a = rng.uniform(700, 2000, n)
        b = motor(a, 60) + rng.normal(0, 5, n)
        return a, b

    train, cal, test = sample(300), sample(199), sample(500)
    net = RandomForestRegressor(
        n_estimators=100, min_samples_leaf=4, random_state=67
    ).fit(train[0][:, None], train[1])
    errors = np.abs(net.predict(cal[0][:, None]) - cal[1])
    q = np.sort(errors)[math.ceil(0.9 * 200) - 1]
    x, r = test
    order = np.argsort(x)
    x = x[order]
    r = r[order]
    y = net.predict(x[:, None])
    radii = np.array([5, q, q])
    targets = np.stack([r, r, r + 12])
    ok = abs(targets - y) <= radii[:, None]
    return collect(
        x,
        r,
        [y, y, y],
        ok.mean(1) * 100,
        train=train,
        cal=cal,
        targets=targets,
        radii=radii,
        errors=errors,
        covered=ok,
    )


FUNCTIONS = [
    kalman,
    gp,
    fourier,
    pca,
    groups,
    power,
    isolation,
    oscillator,
    operator,
    conformal,
]


def run(n, path):
    path.mkdir(parents=True, exist_ok=True)
    with threadpool_limits(limits=1):
        data = FUNCTIONS[n - 58](np.random.default_rng(n))
    assert all(np.isfinite(v).all() for v in data.values())
    np.savez_compressed(path / "data.npz", **data)
    np.savetxt(
        path / "curves.csv",
        np.c_[data["x"], data["ref"], data["y"].T],
        delimiter=",",
        header="x,reference_or_sensor,case1,case2,case3",
        comments="",
        fmt="%.10g",
    )
    summary = {
        "episode": n,
        "experiment": FUNCTIONS[n - 58].__name__,
        "seed": n,
        "scores": data["scores"].tolist(),
        "numpy": np.__version__,
        "torch": torch.__version__,
        "scikit-learn": sklearn.__version__,
    }
    (path / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", "utf8")
    print(n, data["scores"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("number", type=int, choices=range(58, 68))
    p.add_argument("output", type=Path)
    args = p.parse_args()
    run(args.number, args.output)
