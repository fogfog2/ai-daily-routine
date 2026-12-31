"""Count components in the rendered inputs, then edit one linear readout weight."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLORS = ("none", "blue", "red")


def measure(image):
    import cv2 as cv
    import numpy as np
    from scenes import BAND

    r, g, b = np.asarray(image, dtype=np.int16).transpose(2, 0, 1)
    mask = ((r >= 82) & (10 * r >= 15 * g) & (10 * r >= 14 * b)).astype("uint8")

    def components(m):
        n, labels, stats, centers = cv.connectedComponentsWithStats(m, connectivity=8)
        keep = [j for j in range(1, n) if stats[j, 4] >= 600]
        return keep, labels, centers

    ids, labels, centers = components(mask)
    accepted = np.isin(labels, ids)
    upper = components(mask[:BAND])[0]
    assert not np.any(accepted[BAND - 1 : BAND + 1])
    return (
        [len(ids), len(upper)],
        np.uint8(accepted * 255),
        centers[ids].round(2).tolist(),
    )


def key(layout, n, color, overlap):
    return f"{'AB'[layout]}-{n}-{color}" + ("-overlap" if overlap else "")


def capture(out):
    from PIL import Image
    from scenes import frame

    out.mkdir(exist_ok=True, parents=True)
    for folder in ["inputs", "masks"]:
        (out / folder).mkdir(exist_ok=True)
    images = []
    for overlap in [False, True]:
        for layout in [0, 1]:
            for n in [6] if overlap else [4, 5, 6]:
                for color in COLORS:
                    name = key(layout, n, color, overlap)
                    im = frame(n, color, layout, overlap)
                    x, mask, xy = measure(im)
                    im.save(out / "inputs" / (name + ".png"))
                    Image.fromarray(mask).save(out / "masks" / (name + ".png"))
                    images.append(
                        {
                            "id": name,
                            "truth": n,
                            "layout": layout,
                            "color": color,
                            "overlap": overlap,
                            "x": x,
                            "centroids": xy,
                        }
                    )
    return images


def evaluate(images, weights, bias=0, post=False):
    rows = []
    for im in images:
        r, p = im["x"]
        value = weights[0] * r + weights[1] * p + bias - (p if post else 0)
        rows.append(
            {
                "id": im["id"],
                "answer": value,
                "correct": value == im["truth"],
                "delta": value - im["truth"],
            }
        )
    return {
        "weights": weights,
        "bias": bias,
        "post": post,
        "rows": rows,
        "hits": sum(
            row["correct"] for row, im in zip(rows, images) if not im["overlap"]
        ),
        "stress": sum(row["correct"] for row, im in zip(rows, images) if im["overlap"]),
    }


def generate(images=None):
    if images is None:
        images = json.loads((HERE / "measurements.json").read_text("utf8"))
    initial = [1, 0]
    edited = initial.copy()
    edited[1] = -1
    return {
        "base": evaluate(images, initial),
        "bias": evaluate(images, initial, -1),
        "patch": evaluate(images, edited),
        "post": evaluate(images, initial, post=True),
    }


def main(out):
    images = capture(out)
    results = generate(images)
    for name, data in [("values", results), ("measurements", images)]:
        (out / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n", "utf8")
    for im in images:
        print(im["id"], im["x"])
    print({k: (v["hits"], v["stress"]) for k, v in results.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
