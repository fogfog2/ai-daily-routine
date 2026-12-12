"""Orthographic CUDA ray casting with analytic openings, machining grain and soft shadows."""

import ctypes as ct
import math
import os
from functools import cache
from pathlib import Path

import torch
from PIL import Image


@cache
def program():
    torch.cuda.init()
    torch.empty(1, device="cuda")
    folder = Path(torch.__file__).parent / "lib"
    if os.name == "nt":
        lib = ct.CDLL(
            str(next(p for p in folder.glob("nvrtc64_*.dll") if "alt" not in p.name))
        )
        driver = ct.WinDLL("nvcuda.dll")
    else:
        lib = ct.CDLL("libnvrtc.so.12")
        driver = ct.CDLL("libcuda.so.1")
    p = ct.c_void_p()
    src = Path(__file__).with_name("plate.cu").read_bytes()
    assert lib.nvrtcCreateProgram(ct.byref(p), src, b"plate.cu", 0, None, None) == 0
    options = (ct.c_char_p * 2)(b"--use_fast_math", b"--gpu-architecture=compute_80")
    if lib.nvrtcCompileProgram(p, 2, options):
        log = ct.create_string_buffer(16384)
        lib.nvrtcGetProgramLog(p, log)
        raise ValueError(log.value.decode())
    size = ct.c_size_t()
    lib.nvrtcGetPTXSize(p, ct.byref(size))
    code = ct.create_string_buffer(size.value)
    lib.nvrtcGetPTX(p, code)
    lib.nvrtcDestroyProgram(ct.byref(p))
    mod, fn = ct.c_void_p(), ct.c_void_p()
    assert driver.cuModuleLoadData(ct.byref(mod), code) == 0
    assert driver.cuModuleGetFunction(ct.byref(fn), mod, b"plate") == 0
    return driver, fn


def cad(geo, w=960, h=780, az=24, tilt=42, width=100, dx=0, dy=0, ss=2):
    lib, fn = program()
    g = torch.as_tensor(geo, dtype=torch.float32, device="cuda").contiguous()
    img = torch.empty((h, w, 3), device="cuda", dtype=torch.uint8)
    args = [
        ct.c_void_p(img.data_ptr()),
        ct.c_int(w),
        ct.c_int(h),
        ct.c_int(ss),
        ct.c_void_p(g.data_ptr()),
        *[ct.c_float(x) for x in [math.radians(az), math.radians(tilt), width, dx, dy]],
    ]
    params = (ct.c_void_p * len(args))(*map(ct.addressof, args))
    status = lib.cuLaunchKernel(
        fn,
        (w * h + 255) // 256,
        1,
        1,
        256,
        1,
        1,
        0,
        ct.c_void_p(torch.cuda.current_stream().cuda_stream),
        params,
        None,
    )
    if status:
        raise ValueError(status)
    return Image.fromarray(img.cpu().numpy())
