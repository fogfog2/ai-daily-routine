"""Path-traced opening. Move the virtual sensor in 3D, retaining the reference geometry."""

from pathlib import Path
import numpy as np
import av
import cv2
from studio import mi, T, scene

root = Path("move")
root.mkdir(exist_ok=True)
sensor = scene.pop("sensor")
sensor["sampler"]["sample_count"] = 12
studio = mi.load_dict(scene)
for n in range(99):
    path = root / f"{n:03}.png"
    if path.exists():
        continue
    u = n / 98
    u = u * u * (3 - 2 * u)
    sensor["to_world"] = T.look_at(
        origin=[-163 + 63 * u, 104 - 29 * u, 307 - 22 * u],
        target=[0, 2, 6],
        up=[0, 1, 0],
    )
    pic = np.maximum(
        np.array(mi.render(studio, sensor=mi.load_dict(sensor), seed=617)), 0
    )
    pic = np.clip(255 * (1.2 * pic / (1 + 1.1 * pic)) ** (1 / 2.2), 0, 255).astype(
        "uint8"
    )
    pic = cv2.bilateralFilter(pic, 7, 38, 3)
    cv2.imwrite(str(path), cv2.cvtColor(pic, cv2.COLOR_RGB2BGR))
    if n % 10 == 0:
        print(n, flush=True)
with av.open("lens.mp4", "w") as movie:
    track = movie.add_stream("libx264", rate=24)
    track.width, track.height, track.pix_fmt = 720, 480, "yuv420p"
    track.options = {"crf": "12", "threads": "3"}
    for n in range(99):
        img = cv2.imread(str(root / f"{n:03}.png"))
        for pkt in track.encode(av.VideoFrame.from_ndarray(img, format="bgr24")):
            movie.mux(pkt)
    for pkt in track.encode():
        movie.mux(pkt)
