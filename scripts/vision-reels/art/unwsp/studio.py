"""Generate dimensioned bike and small motorcycle models in millimetres."""

from camera import ct, torch, program
from PIL import Image
import numpy as np
from functools import lru_cache
from math import sin, cos, radians, pi

TIRE = (30, 47, 64)
RIM = (121, 153, 165)
SILVER = (185, 203, 206)
FRAME = (250, 98, 37)
TEAL = (5, 145, 147)
STEEL = (58, 80, 99)
GOLD = (238, 167, 45)


@lru_cache(None)
def mesh(kind):
    parts = []

    def rod(a, b, r, c=STEEL):
        parts.append([*a, *b, r, *c])

    def arc(cx, cy, z, R, r, c, start=0, end=2 * pi, n=96):
        p = None
        for t in np.linspace(start, end, n + 1):
            v = (cx + R * cos(t), cy + R * sin(t), z)
            if p is not None:
                rod(p, v, r, c)
            p = v

    motor = kind == "moto"
    half = 595 if motor else 525
    y = 300 if motor else 345
    for x in (-half, half):
        rr = 51 if motor else 21
        arc(x, y, 0, y - rr, rr, TIRE, n=140)
        arc(x, y, 0, y - 2 * rr - 5, 11, RIM)
        arc(x, y, 0, y - 2 * rr - 16, 4, TIRE)
        for j in range(24 if not motor else 8):
            t = j * 2 * pi / (24 if not motor else 8)
            rod(
                (x, y, (-1) ** j * 32),
                (x + (y - 2 * rr - 10) * cos(t), y + (y - 2 * rr - 10) * sin(t), 0),
                2.4 if not motor else 12,
                RIM,
            )
        rod((x, y, -57), (x, y, 57), 32, STEEL)
        arc(x, y, 34, 105 if motor else 66, 10, SILVER)
        if motor:
            arc(x, y, 0, 343, 21, TEAL, 0.32, 2.55, 54)
        for side in (-1, 1):
            if x > 0:
                rod(
                    (x, y, side * 51),
                    (337, 813, side * 41),
                    19 if not motor else 33,
                    FRAME if not motor else SILVER,
                )
            else:
                rod(
                    (x, y, side * 53),
                    (-110, 278, side * 36),
                    13 if not motor else 35,
                    FRAME if not motor else STEEL,
                )
                rod(
                    (x, y, side * 48),
                    (-256, 751, side * 28),
                    11 if not motor else 25,
                    FRAME if not motor else SILVER,
                )
    A = (-110, 278, 0)
    B = (-258, 770, 0)
    C = (329, 817, 0)
    F = (389, 654, 0)
    if not motor:
        for p, q, r in [(A, B, 24), (B, C, 21), (A, F, 30), (F, C, 32)]:
            rod(p, q, r, FRAME)
        rod((-262, 777, 0), (-305, 923, 0), 16, STEEL)
        rod((-398, 930, 0), (-295, 930, 0), 34, TIRE)
        rod((-295, 938, 0), (-183, 929, 0), 23, TIRE)
        rod(C, (290, 940, 0), 18, STEEL)
        rod((290, 940, 0), (391, 969, 0), 19, STEEL)
        rod((391, 969, -252), (391, 969, 252), 13, STEEL)
        for side in (-1, 1):
            rod((391, 969, side * 183), (391, 969, side * 285), 21, TIRE)
            rod((371, 962, side * 169), (300, 918, side * 239), 9, STEEL)
            rod(
                (-110, 278, side * 72),
                (-110 + side * 119, 278 - side * 117, side * 76),
                15,
                TIRE,
            )
            rod(
                (-110 + side * 119, 278 - side * 117, side * 70),
                (-110 + side * 119, 278 - side * 117, side * 184),
                20,
                FRAME,
            )
        for r in (92, 82):
            arc(-110, 278, 60, r, 7, STEEL)
        for j in range(5):
            t = j * 2 * pi / 5
            rod((-110, 278, 60), (-110 + 84 * cos(t), 278 + 84 * sin(t), 60), 9, STEEL)
        arc(-525, 345, 60, 40, 7, TIRE)
        rod((-525, 385, 60), (-110, 370, 60), 6, STEEL)
        rod((-535, 306, 60), (-133, 188, 60), 6, STEEL)
        rod((-110, 278, -80), (-110, 278, 80), 29, RIM)
        for j in range(3):
            rod(
                (60 + 28 * j, 412 + 20 * j, 22),
                (58 + 28 * j, 451 + 20 * j, 22),
                7,
                (255, 218, 130),
            )
    else:
        rod(A, (309, 753, 0), 50, STEEL)
        rod(B, C, 55, TEAL)
        rod((-510, 791, 0), (-105, 755, 0), 55, TIRE)
        rod((-340, 646, 0), (70, 646, 0), 90, TEAL)
        rod((45, 750, 0), (212, 780, 0), 115, TEAL)
        rod((-133, 359, 0), (95, 530, 0), 154, STEEL)
        for i in range(6):
            rod((-85, 385 + i * 34, 136), (130, 385 + i * 34, 136), 10, SILVER)
        rod((-120, 362, 170), (-119, 362, 185), 88, RIM)
        rod((-667, 330, 138), (-158, 228, 143), 46, STEEL)
        rod((275, 444, 0), (221, 211, 105), 20, RIM)
        rod((221, 211, 105), (-422, 245, 134), 21, RIM)
        rod((200, 824, 0), (401, 1030, 0), 22, STEEL)
        rod((425, 805, 0), (488, 814, 0), 75, TIRE)
        rod((474, 814, 0), (504, 820, 0), 63, (255, 224, 134))
        rod((400, 1030, -280), (400, 1030, 280), 25, TIRE)
        rod((-575, 782, 0), (-533, 780, 0), 36, FRAME)
    return np.array(parts, np.float32)


def render(kind, w, h, az=18, el=12, span=1940, center=(0, 510, 0), ss=3):
    g = mesh(kind).copy()
    a, b = radians(az), radians(el)
    mat = np.array(
        [
            [cos(a), 0, -sin(a)],
            [sin(b) * sin(a), -cos(b), sin(b) * cos(a)],
            [sin(a) * cos(b), sin(b), cos(a) * cos(b)],
        ]
    )

    def project(pt):
        return (np.array(pt) - center) @ mat.T * w / span + [w / 2, h / 2, 0]

    for j in (0, 3):
        g[:, j : j + 3] = project(g[:, j : j + 3])
    g[:, 6] *= w / span
    g[:, :7] *= ss
    lib, fn = program()
    gpu = torch.as_tensor(g, device="cuda").contiguous()
    img = torch.zeros((h * ss, w * ss), device="cuda", dtype=torch.long)
    args = [
        ct.c_void_p(img.data_ptr()),
        ct.c_void_p(gpu.data_ptr()),
        ct.c_int(w * ss),
        ct.c_int(h * ss),
    ]
    params = (ct.c_void_p * len(args))(*map(ct.addressof, args))
    rc = lib.cuLaunchKernel(
        fn,
        len(g),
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
    if rc:
        raise ValueError(rc)
    raw = img.view(torch.uint8).view(h * ss, w * ss, 8)
    raw[:, :, 3] = (img != 0).to(torch.uint8) * 255
    buffer = raw[:, :, :4].contiguous().cpu().numpy()
    out = Image.frombytes("RGBA", (w * ss, h * ss), buffer, "raw", "BGRA")
    return out.resize((w, h), Image.Resampling.BOX), project


if __name__ == "__main__":
    out = Image.new("RGB", (880, 1050), "#f5f4ed")
    for i, k in enumerate(["bike", "moto"]):
        a, _ = render(k, 880, 525, 24, 12, 1990)
        out.paste(a, (0, i * 525), a)
    out.save("video-runtime/unwsp/studio.jpg", quality=97)
