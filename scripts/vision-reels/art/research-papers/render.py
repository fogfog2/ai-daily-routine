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
from voice import PROFILE, stamp
from timer_art import panels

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
    subtitle, name, source = ("가중치 편집으로 개념 제거 탐색","UnWSP","arXiv:2612.16657 · Fig. 6, Table 1") if topic=="unwsp" else ("코드로 구조를, 확산으로 질감을","Code as Pixels","arXiv:2612.17346 · Fig. 6, Table 1, Appendix B")
    tx(48,36,"AI CONCEPTS  /  RESEARCH",15,ACCENT,bold=True)
    tx(912,36,f"{scene_no+1:02} / {len(story):02}",15,MUTED,anchor="rm")
    tx(48,84,name,43,bold=True)
    tx(48,126,subtitle,18,MUTED)
    tx(48,179,story[scene_no]["title"],31,bold=True)
    labels=story[scene_no]["labels"]
    scene=story[scene_no]["scene"]
    if scene=="score":
        comparison = (("무피드백","피드백 적용"), (27.5,81.8), "EMMA 물체 · HM")
        if topic=="unwsp" and scene_line==1:
            comparison = (("UnWSP","MACE"), (81.8,86.1), "EMMA 물체 · HM")
        if topic=="unwsp" and scene_line==2:
            comparison = (("무피드백","피드백 적용"), (80.20,95.51), "EMMA 화풍 · FID ↓ · HM 63.1 → 66.0")
        names,data,metric = comparison if topic=="unwsp" else (labels[:2],(13.60,42.00),labels[2])
        for i,(y,v) in enumerate(zip((235,293),data)):
            tx(48,y+16,names[i],17,MUTED,width=156)
            d.rounded_rectangle((215,y,785,y+32),9,fill=PANEL)
            d.rounded_rectangle((215,y,215+570*v/100,y+32),9,fill=ACCENT if i else "#50727a")
            tx(904,y+16, f"{v:.1f}" if topic=="unwsp" and scene_line!=2 else f"{v:.2f}"+("%" if topic=="code-as-pixels" else ""),27,ACCENT if i else INK,anchor="rm",bold=True)
        tx(48,363,metric+(" · 1,000건 · VLM 채점" if topic=="code-as-pixels" else "")+" · 저자 보고",18,GOLD)
    elif topic=="code-as-pixels" and scene in {"question","loop","weights"}:
        src,wrong,draft,mask,merged,protected = panels()
        if scene=="question":
            flow=[(src,"원본 00:24"),(wrong,"단독 모델 사례 00:20"),(draft,"목표 00:04")]
            active=1+scene_line
            note="논문 그림 6의 타이머를 설명용 도식으로 재구성"
        elif scene=="loop":
            flow=[(src,"① 원본"),(draft,"② 코드 초안"),(mask,"③ 픽셀 차이 마스크")]
            active=1 if scene_line==0 else 2
            note=["24 − 20 = 4 · 숫자만 고쳐 쓰기","밝은 획: 원본과 초안의 차이","옅은 영역: 경계까지 포함하도록 확장"][scene_line]
        else:
            flow=[(draft,"① 코드 초안"),(mask,"② 국소 처리 범위"),(merged,"③ 원본과 합성")]
            active=min(scene_line+1,2)
            note=["마스크 안: 질감·조명 정리의 개념도",f"이 도식의 알파 0인 픽셀 {protected:,}개 모두 원본과 일치","밝기 예시: 120 × 0.5 + 130 × 0.5 = 125"][scene_line]
        for i,(panel,label) in enumerate(flow):
            x=48+296*i
            if scene=="question" and scene_line==0 and i==2:
                d.rounded_rectangle((x,205,x+272,338),10,fill=PANEL,outline="#40565b",width=2)
                tx(x+136,270,"?",54,MUTED,anchor="mm",bold=True)
                continue
            d.rounded_rectangle((x,205,x+272,338),10,fill=PANEL,outline=ACCENT if i==active else "#40565b",width=2)
            im.paste(panel.resize((224,112),Image.Resampling.LANCZOS),(x+24,212))
            tx(x+136,349,label,18,ACCENT if i==active else MUTED,anchor="mm",bold=i==active)
            if i<2:
                tx(x+284,263,"›",24,ACCENT,anchor="mm")
        tx(48,378,note,17,GOLD)
    elif topic=="unwsp" and scene in {"bicycle","flow","compare","branches"}:
        def box(x1,y1,x2,y2, active=False):
            d.rounded_rectangle((x1,y1,x2,y2),10,fill=PANEL,outline=ACCENT if active else "#40565b",width=2)
        def arrow(x1,y1,x2,y2):
            d.line((x1,y1,x2,y2),fill=ACCENT,width=2)
            a=math.atan2(y2-y1,x2-x1)
            d.polygon([(x2,y2),(x2-9*math.cos(a-.5),y2-9*math.sin(a-.5)),(x2-9*math.cos(a+.5),y2-9*math.sin(a+.5))],fill=ACCENT)
        def bicycle(x,y,color):
            for cx in (x-47,x+47):
                d.ellipse((cx-22,y-22,cx+22,y+22),outline=color,width=3)
            pts=[(x-47,y),(x-12,y-33),(x+3,y),(x-47,y)]
            d.line(pts,fill=color,width=4)
            d.line([(x+3,y),(x+29,y-32),(x+47,y),(x-12,y-33)],fill=color,width=4)
            d.line((x-23,y-38,x-5,y-38),fill=color,width=4)
            d.line((x+29,y-32,x+22,y-44,x+34,y-44),fill=color,width=4)
        if scene=="bicycle":
            for i,line in enumerate(["‘자전거를 그려 줘’","‘페달 달린 두 바퀴 탈것’"]):
                y=224+64*i
                box(48,y,438,y+53,i==min(scene_line,1))
                tx(67,y+27,line,21)
                arrow(445,y+26,505,y+26)
            box(518,223,904,341,True)
            if scene_line==0:
                d.line((552,298,866,298),fill=MUTED,width=3)
                tx(711,268,"빈 도로",22,MUTED,anchor="mm")
            else:
                bicycle(720,302,ACCENT)
                tx(720,243,"묘사만으로 자전거가 나왔다면?",17,GOLD,anchor="mm")
        if scene=="flow":
            for i,(label,sub) in enumerate(zip(labels,["E[token]","C · 토큰마다 벡터","K와 V · U-Net"])):
                x=48+297*i
                box(x,225,x+264,318,i==scene_line)
                tx(x+132,253,label,23,anchor="mm",bold=True)
                tx(x+132,292,sub,19,ACCENT,anchor="mm")
                if i<2:
                    arrow(x+269,269,x+291,269)
            tx(904,341,"Q = 현재 이미지 특징",16,GOLD,anchor="rm")
        if scene=="compare":
            box(48,225,456,340,scene_line==0)
            box(502,225,904,340,scene_line>=1)
            tx(68,250,labels[0],22,bold=True); tx(522,250,labels[1],22,bold=True)
            tx(68,297,"bicycle, bike → 0",26,ACCENT)
            tx(522,297,"(1, 1) → (1, 0.25)",26,ACCENT,bold=True)
            tx(68,325,"선택한 토큰 행만",16,MUTED)
            tx(522,325,"첫 축 보존 · 두 번째 축 약화",16,MUTED)
        if scene=="branches":
            for i,label in enumerate(["Editor · 패치","SD · 생성 이미지","Tester · 평가"]):
                x=48+297*i
                box(x,225,x+264,284,i==min(scene_line+1,2))
                tx(x+132,253,label,22,anchor="mm",bold=True)
                if i<2:
                    arrow(x+269,254,x+291,254)
            d.line((778,286,778,319,180,319),fill=ACCENT,width=2)
            arrow(180,319,180,288)
            tx(475,339,"피드백 · 강도 수정 또는 원본에서 새 분기",18,GOLD,anchor="mm")
        tx(48,367,"설명용 도식 · 그림 6의 후보는 최종 해결책이 아님",17,GOLD)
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

def write_full_script(story, cues, path):
    scenes={s["scene"]:s for s in story}
    lines=[]
    last=None
    for cue in cues:
        scene=scenes[cue["scene"]]
        if cue["scene"] != last:
            lines.extend(["", scene["title"]])
            last=cue["scene"]
        start=stamp(round(cue["start"] * 1000))
        end=stamp(round(cue["end"] * 1000))
        lines.append(f"{start}–{end}  {scene['lines'][cue['index']][0]}")
    path.write_text("\n".join(lines).strip()+"\n","utf8")

def render(topic, model, work, output):
    if topic == "unwsp":
        return subprocess.run([sys.executable, HERE.parent / "unwsp" / "build.py", model, work, output], check=True)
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
    shutil.copyfile(work/"ko.vtt",output/"ko.vtt")
    write_full_script(story,cues,output/"script.txt")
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
