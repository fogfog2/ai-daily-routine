"""Deterministic NanoVSR ablation, using the authors' pinned model and weights."""

import hashlib
import importlib.util
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image
import torch

HERE = Path(__file__).resolve().parent
COMMIT = "73caf14d6ddf9fd115165c5546be62aacf49b6a2"
GH = "https://github.com/filippawlicki/nanovsr"
ASSETS = {
    "upstream/models/nanovsr.py": (
        f"https://raw.githubusercontent.com/filippawlicki/nanovsr/{COMMIT}/models/nanovsr.py",
        "4fc13cad5421cd1e8bbb456734d3d7bbe305a979686fb096429e96dbbca67aeb",
    ),
    "oneway.pth": (
        GH + "/releases/download/v1.1/nanovsr_226k_oneway.pth",
        "44ec99b081b981b02ec743c3c8db120259e71ffd648e01aa86243b405568f1d1",
    ),
    "226k.pth": (
        GH + "/releases/download/v1.0/nanovsr_226k.pth",
        "be3df12f2a0d99d9699656aa4a85a51c119663aa84c7040ac6580a0215d0b00e",
    ),
}


def source(out):
    for name, (url, digest) in ASSETS.items():
        p = out / name
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            with urllib.request.urlopen(url, timeout=60) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(name)
            p.write_bytes(data)
        if (
            hashlib.sha256(
                p.read_bytes().replace(b"\r\n", b"\n")
                if name.endswith(".py")
                else p.read_bytes()
            ).hexdigest()
            != digest
        ):
            raise ValueError(name)
    spec = importlib.util.spec_from_file_location(
        "nanovsr", out / "upstream/models/nanovsr.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(a, b):
    mse = np.mean((a.astype(float) - b) ** 2)
    return round(float(10 * np.log10(255**2 / mse)), 6)


def rgb(t):
    return t[0].permute(1, 2, 0).clamp(0, 1).mul(255).round().byte().numpy()


@torch.inference_mode()
def run(out):
    torch.set_num_threads(1)
    torch.manual_seed(83)
    module = source(out)
    photo = HERE / "strawberry.jpg"
    if not photo.exists():
        photo = HERE.parent / "produce-lab/strawberry.jpg"
    assert (
        hashlib.sha256(photo.read_bytes()).hexdigest()
        == "37411ede1ac0bb41c69de3318e813d6efb930512320440b66611e4c4ae058dff"
    )
    image = Image.open(photo).convert("RGB")
    model = module.NanoVSROneway(32, 8)
    both = module.NanoVSR(32, 8)
    results = dict(cases={}, parameters={}, fusion_max_abs={})
    for m, name in [(model, "oneway"), (both, "226k")]:
        data = torch.load(out / (name + ".pth"), map_location="cpu", weights_only=True)
        m.load_state_dict(
            data.get(
                "params_ema", data.get("params", data.get("model_state_dict", data))
            )
        )
        m.eval()
    arrays = {}
    for key, stride in [
        ("shift", 1),
        ("still", 0),
        ("whole", 4),
        ("fast", 16),
        ("cut", 1),
    ]:
        frames = []
        for t in range(-7, 8):
            x = 576 + t * stride
            y = 520 + (900 if key == "cut" and t < 0 else 0)
            frame = image.crop((x, y, x + 448, y + 448))
            if t == 0:
                target = np.asarray(frame)
            frames.append(frame.resize((112, 112), Image.Resampling.BICUBIC))
        lr = np.stack(frames)
        clip = torch.from_numpy(lr).permute(0, 3, 1, 2).contiguous().float()[None] / 255
        if key == "shift":
            arrays.update(gt=target, input=lr[7])
            for m, name in [(model, "oneway"), (both, "226k")]:
                before = m(clip)[:, 7]
                m.switch_to_deploy()
                m.eval()
                delta = (before - m(clip)[:, 7]).abs().max().item()
                assert delta < 1e-4
                results["fusion_max_abs"][name] = delta
                results["parameters"][name] = sum(p.numel() for p in m.parameters())
        assert np.array_equal(arrays["input"], lr[7]) and np.array_equal(
            arrays["gt"], target
        )
        state = None
        for i in range(7):
            _, state = model.step(clip[:, i], state)
        arrays[key + "_lr"] = lr
        arrays[key + "_history"] = state[0].abs().mean(0).numpy()
        current, next_state = model.step(clip[:, 7], state)
        arrays[key + "_current"] = next_state[0].abs().mean(0).numpy()
        single = model.step(clip[:, 7])[0]
        predicted = {
            "bicubic": np.asarray(
                frames[7].resize((448, 448), Image.Resampling.BICUBIC)
            ),
            "reset": rgb(single),
            "past": rgb(current),
            "both": rgb(both(clip)[:, 7]),
        }
        row = {}
        for method, output in predicted.items():
            roi = np.s_[144:304, 144:304]
            arrays[key + "_" + method] = output
            row[method] = [score(output, target), score(output[roi], target[roi])]
        results["cases"][key] = row
        print(key, row, flush=True)
    np.savez_compressed(out / "measures.npz", **arrays)
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n", "utf8")


if __name__ == "__main__":
    run(Path(sys.argv[1] if len(sys.argv) > 1 else "replay"))
