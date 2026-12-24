"""Run on the supplied reference.png. All comparisons use decoded, lossless pixels."""

import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from skimage.metrics import structural_similarity, peak_signal_noise_ratio
import lpips
import torch

SEED = 20261224


def components(x, y):
    def g(a):
        return gaussian_filter(a, 1.5, radius=5)[5:-5, 5:-5]

    u, v = g(x), g(y)
    varx, vary, cov = g(x * x) - u * u, g(y * y) - v * v, g(x * y) - u * v
    c1, c2 = (255 * 0.01) ** 2, (255 * 0.03) ** 2
    luminance = (2 * u * v + c1) / (u * u + v * v + c1)
    contrast_structure = (2 * cov + c2) / (varx + vary + c2)
    return luminance, contrast_structure


def run(root):
    torch.set_num_threads(4)
    model = lpips.LPIPS(net="squeeze", version="0.1").cpu().eval()
    x = np.asarray(Image.open(root / "reference.png").convert("L"), dtype=np.float64)
    assert x.shape == (320, 480) and x.min() >= 24 and x.max() <= 231
    sign = np.random.Generator(np.random.PCG64(SEED)).choice([-1, 1], size=x.shape)

    def rgb(a):
        return torch.from_numpy(a.astype("float32")).repeat(1, 3, 1, 1) / 127.5 - 1

    def compare(key, y):
        assert y.min() >= 0 and y.max() <= 255
        if key != "reference":
            Image.fromarray(y.astype("uint8")).save(root / f"{key}.png")
        delta = y - x
        mse = float(np.mean(delta**2))
        psnr = float(peak_signal_noise_ratio(x, y, data_range=255)) if mse else None
        val, field = structural_similarity(
            x,
            y,
            data_range=255,
            gaussian_weights=True,
            sigma=1.5,
            win_size=11,
            use_sample_covariance=False,
            full=True,
        )
        field = field[5:-5, 5:-5]
        l, cs = components(x, y)
        assert np.max(np.abs(l * cs - field)) < 1e-9 and abs(val - field.mean()) < 1e-10
        np.savez_compressed(
            root / f"{key}.npz",
            diff=delta.astype("int16"),
            ssim=field,
            luminance=l,
            contrast_structure=cs,
        )
        with torch.no_grad():
            value, layers = model(rgb(x), rgb(y), retPerLayer=True)
            contributions = [layer.item() for layer in layers]
            assert abs(sum(contributions) - value.item()) < 1e-6
        return dict(
            mse=mse,
            psnr=psnr,
            ssim=float(val),
            lpips=value.item(),
            layers=contributions,
        )

    rows = {"reference": compare("reference", x)}
    assert rows["reference"]["ssim"] == 1 and rows["reference"]["lpips"] == 0
    for d in (5, 10, 20):
        a, b = x + d, x + sign * d
        assert np.array_equal((a - x) ** 2, (b - x) ** 2)
        for name, im in [("A", a), ("B", b)]:
            key = f"{name}{d}"
            rows[key] = compare(key, im)
            assert rows[key]["mse"] == d * d
    c = np.column_stack((x[:, 0], x[:, :-1]))
    rows["shift"] = compare("shift", c)
    assert np.array_equal(c[:, 1:], x[:, :-1])
    record = dict(
        seed=SEED,
        width=480,
        height=320,
        valid_windows=470 * 310,
        rows=rows,
        realigned_mse=float(np.mean((c[:, 1:] - x[:, :-1]) ** 2)),
    )
    (root / "results.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8"
    )
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    import sys

    run(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
