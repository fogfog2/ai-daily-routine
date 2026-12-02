"""Grad-CAM matched-shot comparison. Python 3.9+, ffmpeg, ffprobe."""
import argparse
import json
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "run"
ART = ROOT.parent / "art" / "gradcam"
SECONDS = 6.109
SERVER = "http://127.0.0.1:8188"
SOURCE = "https://fogfog2.github.io/ai-concepts/media/vision/gradcam-class-map/video.mp4"
TEMPLATE = "https://raw.githubusercontent.com/Comfy-Org/workflow_templates/68e41b1161d056f13a4d17be97f9b6eb7bb5282c/templates/video_ltx2_5_i2v.json"
PROMPT = ("Locked camera, vertical educational diagram. Preserve the exact cat on the left "
          "and coffee cup on the right and their positions. Fade the cat heatmap down and "
          "fade the coffee heatmap up, ending with the cup emphasized. Keep both photos "
          "motionless. No camera move, text, labels, speech or music.")


def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def prepare(source):
    ff("-ss", "15.891", "-i", source, "-t", SECONDS, "-c:v", "libx264", "-c:a", "aac", RUN / "baseline.mp4")
    for label in ("cat", "coffee"):
        ff("-i", ART / f"overlay-{label}.png", "-vf",
           "scale=288:-2,pad=288:512:(ow-iw)/2:(oh-ih)/2:color=0x121820",
           "-frames:v", 1, RUN / f"{label}.png")
    with urllib.request.urlopen(TEMPLATE) as response:
        workflow = json.load(response)
    for node in workflow["nodes"]:
        if node["type"] == "LoadImage":
            node["widgets_values"][0] = "cat.png"
        elif node["type"] == "ResolutionSelector":
            node["widgets_values"][0] = "9:16 (Portrait Widescreen)"
        elif str(node.get("widgets_values", [""])[0]).startswith("Use the provided start image"):
            node["widgets_values"][0] = PROMPT
            node["widgets_values"][2] = 8
    (RUN / "ltx-local.json").write_text(json.dumps(workflow))
    (RUN / "prompt.txt").write_text(PROMPT, encoding="utf8")


def blend(comfy):
    # Native Comfy nodes interpolate between two measured maps without model weights.
    graph = {}
    def node(name, **inputs):
        key = str(len(graph) + 1)
        graph[key] = dict(class_type=name, inputs=inputs)
        return [key, 0]
    frames = []
    for label in ("cat", "coffee"):
        name = f"vision-lab-{label}.png"
        shutil.copyfile(RUN / f"{label}.png", comfy / "input" / name)
        frames.append(node("LoadImage", image=name))
    batch = frames[0]
    for i in range(1, 31):
        frame = node("ImageBlend", image1=frames[0], image2=frames[1],
                     blend_factor=i / 30, blend_mode="normal")
        batch = node("ImageBatch", image1=batch, image2=frame)
    video = node("CreateVideo", images=batch, fps=5.0)
    node("SaveVideo", video=video, filename_prefix="vision-lab/blend", format="mp4", codec="h264")
    req = urllib.request.Request(SERVER + "/prompt", json.dumps({"prompt": graph}).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as response:
        print(response.read().decode())


def compare(files):
    inputs, filters = [], []
    for i, file in enumerate([RUN / "baseline.mp4", *files]):
        duration = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=duration", "-of", "json", file], text=True))["streams"][0]["duration"])
        if duration < SECONDS - 0.12:
            raise SystemExit(f"{file} is too short ({duration}s); generate at least {SECONDS}s")
        inputs.extend(["-i", file])
        filters.append(f"[{i}:v]fps=15,scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}]")
    n = len(files) + 1
    filters.append("".join(f"[v{i}]" for i in range(n)) + f"hstack=inputs={n}[out]")
    ff(*inputs, "-filter_complex", ";".join(filters), "-map", "[out]", "-map", "0:a:0",
       "-t", SECONDS, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", RUN / "comparison.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("prepare").add_argument("--source", default=SOURCE)
    commands.add_parser("blend").add_argument("comfy", type=Path)
    commands.add_parser("compare").add_argument("videos", nargs="+", type=Path)
    args = parser.parse_args()
    RUN.mkdir(exist_ok=True)
    if args.cmd == "prepare":
        prepare(args.source)
    elif args.cmd == "blend":
        blend(args.comfy)
    else:
        compare(args.videos)
