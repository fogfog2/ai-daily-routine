#!/usr/bin/env bash
set -euo pipefail
# Linux/WSL2, NVIDIA driver, Python 3.12 and a matching torch CUDA wheel.
root="${VISION_COMFY_DIR:-$PWD/run/ComfyUI}"
revision=501d2bcd01b3fb0ac1720fdf9b9d0a943a97b316
if [[ ! -d "$root/.git" ]]; then
  mkdir -p "$root"
  git -C "$root" init -q
  git -C "$root" fetch --depth 1 https://github.com/Comfy-Org/ComfyUI "$revision"
  git -C "$root" checkout --detach FETCH_HEAD
fi
cd "$root"
[[ "$(git rev-parse HEAD)" == "$revision" ]] || { echo 'Use a fresh VISION_COMFY_DIR for the pinned version'; exit 1; }
if [[ ! -x .venv/bin/python ]]; then python3.12 -m venv .venv; fi
if [[ "${1:-}" == --cpu ]]; then
  index=https://download.pytorch.org/whl/cpu
  flags=(--cpu)
else
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
  index="${TORCH_INDEX_URL:?Set TORCH_INDEX_URL to the CUDA wheel index for your driver at pytorch.org/get-started/locally/}"
  flags=()
fi
.venv/bin/python -m pip install torch torchvision --index-url "$index"
.venv/bin/python -m pip install -r requirements.txt
if [[ "${1:-}" != --cpu ]]; then
  .venv/bin/python -c 'import torch; assert torch.cuda.is_available(), "CUDA unavailable"; print(torch.cuda.get_device_properties(0))'
fi
exec .venv/bin/python main.py --listen 127.0.0.1 "${flags[@]}"
