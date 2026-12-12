"""Orthographic CUDA ray casting with depth-tested tube geometry."""

import ctypes as ct
import os
from functools import cache
from pathlib import Path

import torch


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
    src = Path(__file__).with_name("bicycle.cu").read_bytes()
    assert lib.nvrtcCreateProgram(ct.byref(p), src, b"bicycle.cu", 0, None, None) == 0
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
    assert driver.cuModuleGetFunction(ct.byref(fn), mod, b"draw") == 0
    return driver, fn
