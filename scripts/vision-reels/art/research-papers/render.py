"""Render one narrated research lesson with Supertonic 3 F2 and Pillow/FFmpeg.

python render.py unwsp /path/to/supertonic-3 /path/to/runtime /path/to/ai-concepts/media/vision/unwsp
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "vit"))
from speech import narrate  # shared Korean narration and speech-driven cue sheet
from voice import PROFILE

W, H = 960, 540
INK = "#e6eee8"
MUTED = "#a6bab5"
ACCENT = "#57e2bd"
GOLD = "#ffca82"
BG = "#101c21"
PANEL = "#182b31"

def font(size, bold=False):
    root = Path("/usr/share/fonts/opentype/noto")
    name = root / f"NotoSansCJK-{'Bold' if bold else 'Regular'}.ttc"
    if name.exists():
        return ImageFont.truetype(str(name), size, index=1)
    return ImageFont.truetype("malgunbd.ttf" if bold else "malgun.ttf", size)

def draw_frame(topic, story, cue, scene_no, scene_line, nlines):
    im = Image.new("RGB", (W,H), BG)
    d = ImageDraw.Draw(im)
    def tx(x, y, s, size=22, fill=INK, anchor="lm", bold=False, width=None):
        f = font(size,bold)
        if width:
            while d.textlength(s,font=f)>width and size>13:
                size -= 1
                f=font(size,bold)
        d.text((x,y),s,font=f,fill=fill,anchor=anchor)
    for x in range(0,W,32):
        d.line((x,0,x,H),fill="#14232a")
    for y in range(0,H,32):
        d.line((0,y,W,y),fill="#14232a")
    subtitle, name, source = ("가중치 편집으로 개념 제거 탐색","UnWSP","arXiv:2612.16657 · Fig. 6, Table 1") if topic=="unwsp" else ("코드로 구조를, 확산으로 질감을","Code as Pixels","arXiv:2612.17346 · Fig. 6, Appendix C")
    tx(48,36,"AI CONCEPTS  /  RESEARCH",15,ACCENT,bold=True)
    tx(912,36,f"{scene_no+1:02} / {len(story):02}",15,MUTED,anchor="rm")
    tx(48,84,name,43,bold=True)
    tx(48,126,subtitle,18,MUTED)
    tx(48,179,story[scene_no]["title"],31,bold=True)
    labels=story[scene_no]["labels"]
    scene=story[scene_no]["scene"]
    if scene=="score":
        data=(27.5,81.8) if topic=="unwsp" else (69.90,79.88)
        for i,(y,v) in enumerate(zip((235,293),data)):
            tx(48,y+16,labels[i],17,MUTED,width=156)
            d.rounded_rectangle((215,y,785,y+32),9,fill=PANEL)
            d.rounded_rectangle((215,y,215+570*v/100,y+32),9,fill=ACCENT if i else "#50727a")
            tx(904,y+16, f"{v:.1f}" if topic=="unwsp" else f"{v:.2f}",27,ACCENT if i else INK,anchor="rm",bold=True)
        tx(48,363,labels[2]+" · 논문 저자 보고",18,GOLD)
    else:
        for i,label in enumerate(labels):
            x=48+296*i
            on=(i==min(2,round(scene_line*2/max(1,nlines-1))))
            d.rounded_rectangle((x,229,x+272,331),13,fill=PANEL,outline=ACCENT if on else "#40565b",width=2)
            tx(x+16,249,f"0{i+1}",15,ACCENT if on else MUTED)
            tx(x+136,286,label,25,anchor="mm",bold=True,width=244)
            if i<2:
                tx(x+284,280,"›",24,ACCENT,anchor="mm")
        tx(48,363,"원리 설명용 도식 · 모델 실행 결과 아님",18,GOLD)
    d.rounded_rectangle((44,399,916,478),12,fill="#0b161a",outline="#345257",width=1)
    words=cue["text"].split()
    lines=[""]
    f=font(25)
    for word in words:
        candidate=(lines[-1]+" "+word).strip()
        if lines[-1] and d.textlength(candidate,font=f)>806:
            lines.append(word)
        else:
            lines[-1]=candidate
    assert len(lines)<=2, cue
    for i,line in enumerate(lines):
        tx(480,438+(i-(len(lines)-1)/2)*31,line,25,anchor="mm",width=806)
    tx(48,510,source,15,MUTED)
    return im

def render(topic, model, work, output):
    story=json.loads((HERE/f"{topic}.json").read_text("utf8"))
    narrate(model,work,story)
    cues=json.loads((work/"timeline.json").read_text("utf8"))
    output.mkdir(parents=True,exist_ok=True)
    scene_names=[s["scene"] for s in story]
    concat=[]
    charts=[]
    for k,cue in enumerate(cues):
        no=scene_names.index(cue["scene"])
        im=draw_frame(topic, story, cue,no,cue["index"],len(story[no]["lines"]))
        path=work/f"frame-{k:02}.png"
        im.save(path)
        if not charts or cues[k-1]["scene"]!=cue["scene"]:
            charts.append(im.resize((480,270)))
        start=0 if k==0 else cues[k-1]["until"]
        span=cue["until"]-start
        concat.extend([f"file '{path.resolve()}'",f"duration {span:.6f}"])
        if k==0:
            im.save(output/"overview.preview.jpg",quality=91)
    concat.append(f"file '{path.resolve()}'")
    montage=Image.new("RGB",(960,270*math.ceil(len(charts)/2)),BG)
    for i,img in enumerate(charts):
        montage.paste(img,((i%2)*480,(i//2)*270))
    montage.save(work/"check.jpg",quality=88)
    (work/"frames.txt").write_text("\n".join(concat)+"\n","utf8")
    for name in ("ko.vtt","script.txt"):
        shutil.copyfile(work/name,output/name)
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(work/"frames.txt"),
                    "-i",str(work/"voice.wav"),"-vf","fps=24,format=yuv420p","-c:v","libx264","-preset","fast","-crf","23",
                    "-af",PROFILE["audioFilter"],"-ar",str(PROFILE["sampleRate"]),"-c:a","aac","-b:a",PROFILE["bitrate"],
                    "-movflags","+faststart","-shortest",str(output/"overview.mp4")],check=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("topic", choices=["unwsp","code-as-pixels"])
    for arg in ("model","work","output"):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    render(a.topic,a.model,a.work,a.output)
