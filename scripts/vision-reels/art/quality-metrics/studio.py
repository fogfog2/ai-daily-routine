"""A fictitious 128 mm rangefinder. Coordinates are in mm. Run inside the work directory."""

from pathlib import Path
from math import sin, cos, pi

import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import mitsuba as mi

mi.set_variant("scalar_rgb")
T = mi.ScalarTransform4f


def rgb(v):
    return dict(type="rgb", value=v)


def paint(v):
    return dict(type="diffuse", reflectance=rgb(v))


def metal(v, alpha=0.24):
    return dict(
        type="roughconductor",
        material="Al",
        alpha=alpha,
        distribution="ggx",
        specular_reflectance=rgb(v),
    )


silver = metal([0.82, 0.85, 0.85], 0.25)
rim = metal(0.74, 0.13)
graphite = metal([0.068, 0.077, 0.085], 0.27)
black = metal([0.026, 0.029, 0.032], 0.38)
hide = paint([0.021, 0.023, 0.025])
orange = paint([0.9, 0.076, 0.009])
ivory = paint(0.85)
glass = metal([0.035, 0.14, 0.21], 0.08)
scene = dict(
    type="scene",
    integrator=dict(type="path", max_depth=5),
    sky=dict(type="constant", radiance=rgb([0.19, 0.22, 0.26])),
)


def add(**props):
    scene["p" + str(len(scene))] = props


def panel(x, y, z, w, h, d, r, mat):
    # Extruded rounded rectangle with a short chamfer on each face.
    e = min(0.45, d * 0.22, r * 0.48)
    verts = []
    for dz, b in [(-d / 2, e), (-d / 2 + e, 0), (d / 2 - e, 0), (d / 2, e)]:
        for j, (a, c) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            for t in np.linspace(j * pi / 2, (j + 1) * pi / 2, 14):
                verts.append(
                    (
                        x + a * (w / 2 - r) + (r - b) * cos(t),
                        y + c * (h / 2 - r) + (r - b) * sin(t),
                        z + dz,
                    )
                )
    n = len(verts) // 4
    faces = []
    for i in range(n):
        j = (i + 1) % n
        for k in range(3):
            p, q = k * n + i + 1, k * n + j + 1
            faces.extend([(p, q, q + n), (p, q + n, p + n)])
        if i and i < n - 1:
            faces.extend([(1, j + 1, i + 1), (3 * n + 1, 3 * n + i + 1, 3 * n + j + 1)])
    name = "body%d.obj" % len(scene)
    Path(name).write_text(
        "".join("v %f %f %f\n" % p for p in verts)
        + "".join("f %d %d %d\n" % p for p in faces)
    )
    add(type="obj", filename=name, face_normals=True, bsdf=mat)


def cylinder(x, y, z, r, h, m, top=False):
    tr = T.translate([x, y, z]) @ T.rotate([1, 0, 0], -90 if top else 0)
    add(
        type="cylinder",
        radius=r,
        p0=[x, y, z],
        p1=[x, y + h if top else y, z if top else z + h],
        bsdf=m,
    )
    add(type="disk", to_world=tr @ T.translate([0, 0, h]) @ T.scale([r, r, 1]), bsdf=m)


def bar(x, y, z, w, h, d, deg, mat):
    add(
        type="cube",
        to_world=T.translate([x, y, z])
        @ T.rotate([0, 0, 1], deg)
        @ T.scale([w / 2, h / 2, d / 2]),
        bsdf=mat,
    )


def badge(x, y, z, w, h, im, file):
    im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(file)
    add(
        type="rectangle",
        to_world=T.translate([x, y, z]) @ T.scale([w / 2, h / 2, 1]),
        bsdf=dict(type="diffuse", reflectance=dict(type="bitmap", filename=file)),
    )


def letters(s, size, dim, color, bg):
    im = Image.new("RGB", dim, bg)
    ImageDraw.Draw(im).text(
        (dim[0] / 2, dim[1] / 2),
        s,
        fill=color,
        font=ImageFont.truetype("segoeuib.ttf", size),
        anchor="mm",
    )
    return im


panel(0, 0, 0, 128, 72, 35, 6, graphite)
panel(0, 26.4, 0, 129, 19, 36, 4, silver)
panel(0, -32, 0, 129, 8, 36, 3, silver)
panel(0, -5.5, 0, 129, 44, 36, 2, hide)
panel(-53, -5, 18, 17, 44, 7, 4, graphite)
for x in np.arange(-60, -45, 0.84):
    bar(x, -5, 21.55, 0.36, 36, 0.18, 0, black)
for x in [-47, 47]:
    cylinder(x, 35, 0, 11, 2, graphite, True)
    cylinder(x, 37, 0, 10.8, 5, silver, True)
    cylinder(x, 42, 0, 9, 0.65, graphite, True)
    cylinder(x, 42.65, 0, 7, 0.36, silver, True)
    for a in np.linspace(0, 2 * pi, 72, endpoint=False):
        cylinder(x + 10.8 * cos(a), 37, 10.8 * sin(a), 0.17, 4.8, graphite, True)
cylinder(-28, 36, 3, 5, 2, rim, True)
cylinder(-28, 38, 3, 4, 2.2, orange, True)
panel(46, 26.6, 18, 26, 14, 3, 2.5, graphite)
panel(46, 26.6, 19.5, 21, 10, 1, 1.4, glass)
panel(44, 27, 20, 13, 6, 0.5, 1, black)
panel(24, 26.5, 18, 9, 10, 2, 1.2, rim)
panel(24, 26.5, 19, 7, 8, 1, 1.2, glass)
badge(
    -43,
    26,
    18.1,
    28,
    7,
    letters("L U M A", 93, (490, 123), "#10191b", "#c6cbcc"),
    "luma.png",
)
badge(
    -35, 4, 18.2, 13, 5, letters("X  1", 68, (230, 98), "#ecece1", "#232728"), "x1.png"
)
cylinder(-19, 26, 18, 4.1, 0.9, orange)
for x, y in [(-61, 26), (-55, -32), (55, -32), (60, 11)]:
    cylinder(x, y, 18, 1.05, 0.19, graphite)
    bar(x, y, 18.22, 1.6, 0.26, 0.1, 35, silver)
# Lens barrel and engraved bezel
X, Y = 6, -1


def lens(z, r, h, m):
    cylinder(X, Y, z, r, h, m)


lens(17, 33, 3, black)
lens(20, 32.6, 2, silver)
lens(22, 31, 5, graphite)
lens(27, 31.1, 1, orange)
lens(28, 30, 8, black)
for a in np.linspace(0, 2 * pi, 150, endpoint=False):
    bar(X + 30 * cos(a), Y + 30 * sin(a), 32, 0.72, 0.66, 7.2, a * 180 / pi, graphite)
lens(36, 30, 0.7, silver)
lens(36.7, 30.1, 2, graphite)
lens(38.7, 30, 1, black)
lens(39.7, 29.4, 0.42, rim)
lens(40.12, 28.9, 0.32, black)
for i in range(100):
    a = 2 * pi * i / 100
    t = 1.64 if i % 5 == 0 else 0.74
    bar(
        X + (28 - t / 2) * cos(a),
        Y + (28 - t / 2) * sin(a),
        40.5,
        t,
        0.33,
        0.11,
        360 * i / 100,
        orange if i == 25 else ivory,
    )
for i in range(9):
    lens(40.5 + 0.1 * i, 24.6 - i * 0.59, 0.10, black if i % 2 else graphite)
lens(41.4, 19, 0.23, glass)
# Optical coating represented by a curved reflector and a radial texture.
n = 1000
yy, xx = np.mgrid[-1 : 1 : complex(n), -1 : 1 : complex(n)]
r = np.hypot(xx, yy)
a = np.arctan2(yy, xx)
p = np.ones((n, n, 3)) * [5, 10, 17]
p += np.exp(-(((r - 0.76) / 0.14) ** 2))[:, :, None] * np.array([6, 33, 52])
p += np.exp(-(((r - 0.52) / 0.05) ** 2))[:, :, None] * np.array([22, 7, 13])
for radius in [0.28, 0.30, 0.42, 0.6, 0.69, 0.84, 0.88, 0.92, 0.95, 0.98]:
    p += np.exp(-(((r - radius) / 0.007) ** 2))[:, :, None] * [18, 25, 35]
for x, y, s, t, c in [
    (-0.42, -0.46, 0.32, 0.13, [98, 172, 181]),
    (0.47, 0.45, 0.2, 0.08, [172, 58, 12]),
    (-0.24, -0.25, 0.08, 0.065, [200, 229, 242]),
    (0.08, 0.09, 0.05, 0.05, [63, 160, 140]),
]:
    p += (
        np.exp(
            -(
                (
                    ((xx - x) * 0.82 - (yy - y) * 0.57) ** 2 / s**2
                    + ((xx - x) * 0.57 + (yy - y) * 0.82) ** 2 / t**2
                )
                ** 1.6
            )
        )[:, :, None]
        * c
    )
Image.fromarray(p.clip(0, 255).astype("uint8")).save("optics.png")
Image.fromarray(((r <= 1) * 255).astype("uint8")).save("circle.png")
add(
    type="rectangle",
    to_world=T.translate([X, Y, 41.65]) @ T.scale([18.8, 18.8, 1]),
    bsdf=dict(
        type="mask",
        opacity=dict(type="bitmap", filename="circle.png"),
        nested=dict(
            type="diffuse", reflectance=dict(type="bitmap", filename="optics.png")
        ),
    ),
)
# Floor, key, fill and edge light
add(
    type="rectangle",
    to_world=T.translate([0, -36.15, 0]) @ T.rotate([1, 0, 0], -90) @ T.scale(2500),
    bsdf=paint([0.075, 0.13, 0.135]),
)
for pos, sz, col in [
    ([-110, 155, 100], [98, 92], [6.6, 6.5, 6.2]),
    ([150, 96, 90], [44, 98], [2.2, 3.2, 3.7]),
    ([13, 120, -108], [90, 25], [8, 6, 4]),
]:
    add(
        type="rectangle",
        to_world=T.look_at(origin=pos, target=[0, 0, 0], up=[0, 1, 0])
        @ T.scale([*sz, 1]),
        emitter=dict(type="area", radiance=rgb(col)),
    )
w = 1440 if "final" in sys.argv else 720
scene["sensor"] = dict(
    type="perspective",
    fov=30,
    fov_axis="x",
    to_world=T.look_at(origin=[-100, 75, 285], target=[0, 2, 6], up=[0, 1, 0]),
    film=dict(
        type="hdrfilm", width=w, height=w * 2 // 3, rfilter=dict(type="gaussian")
    ),
    sampler=dict(type="independent", sample_count=256 if w == 1440 else 20),
)
if __name__ == "__main__":
    data = np.array(mi.render(mi.load_dict(scene), seed=617))
    data = np.maximum(data, 0)
    data = (1.2 * data / (1 + 1.1 * data)) ** (1 / 2.2)
    out = Image.fromarray((255 * data).clip(0, 255).astype("uint8"))
    out.save("studio.png")
    grey = np.asarray(out.convert("L").resize((480, 320), Image.Resampling.LANCZOS))
    Image.fromarray(np.rint(24 + grey * 0.81).astype("uint8")).save("reference.png")
