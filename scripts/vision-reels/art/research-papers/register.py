"""Register one finished document and lesson after media has passed QA."""
import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAGES = ROOT / "site-pages"
INFO = {
    "unwsp": ("UnWSP", "단어를 막는 것과 개념을 지우는 것은 다르다", "align",
              "가중치 패치와 생성 결과 피드백으로 개념 억제·보존·화질의 균형을 찾는 방법.", ["vision","generative","alignment"],
              "자전거 예로, 단어를 막는 것과 모델의 행동을 바꾸는 것이 어떻게 다른지 확인해 보세요.", "가중치 편집"),
    "code-as-pixels": ("Code as Pixels", "정확한 구조는 코드로, 자연스러운 질감은 모델로", "train",
                      "픽셀 초안과 차이 마스크를 이용해 동결된 모델로 수정 지역만 자연스럽게 다듬는 방법.", ["vision","generative","training"],
                      "24초에서 20초가 지난 타이머를 예로, 코드의 구조 제어와 동결 모델의 국소 디노이징을 비교해 보세요.", "이미지 생성·편집"),
}

def amend_generator(path, marker, link):
    text=path.read_text("utf8")
    if link not in text:
        assert text.count(marker)==1,(path,marker)
        text=text.replace(marker,marker+link,1)
        path.write_text(text,"utf8")

def register(slug, day):
    date.fromisoformat(day)
    title, sub, stage, summary, tags, reason, topic=INFO[slug]
    script=ROOT/"scripts/docs"/("gen_unwsp.py" if slug=="unwsp" else "gen_code_as_pixels.py")
    text=script.read_text("utf8")
    text=re.sub(r"(eyebrow='[^']* · )\d{4}-\d{2}-\d{2}",r"\g<1>"+day,text)
    text=re.sub(r"date='\d{4}-\d{2}-\d{2}'","date='"+day+"'",text)
    script.write_text(text,"utf8")
    if slug=="unwsp":
        edits=[
            ("gen_weight_space.py","<h2><span class=\"n\">05</span>어디에 쓰고, 어떻게 검증할 것인가</h2>",'<p>후속 연구 <a href="unwsp.html">UnWSP</a>는 확산 모델을 대상으로 Editor의 가중치 패치와 Tester의 이미지 평가를 반복해 개념 억제를 탐색한다.</p>'),
            ("gen_diffusion.py","READING = [",'\n    \'<a href="unwsp.html">UnWSP</a> — 단어 차단과 개념 억제를 구분하는 가중치 편집 사례.\','),
        ]
    else:
        edits=[
            ("gen_unwsp.py","READING = [",'\n    \'<a href="code-as-pixels.html">Code as Pixels</a> — 가중치 대신 생성 중 픽셀을 편집하는 대조 사례.\','),
            ("gen_diffusion.py","READING = [",'\n    \'<a href="code-as-pixels.html">Code as Pixels</a> — 생성 중 잠재 상태를 디코딩하고 코드로 편집하는 방법.\','),
        ]
    for name,marker,link in edits:
        path=script.parent/name
        amend_generator(path,marker,link)
        # Preserve all existing authored additions/media in sibling HTML; update only backlink.
        target={"gen_weight_space.py":"weight-space-programming","gen_diffusion.py":"diffusion-models","gen_unwsp.py":"unwsp"}[name]
        html=PAGES/"docs"/(target+".html")
        updated=html.read_text("utf8")
        href=slug+".html"
        if href not in updated:
            anchor=f'<p>관련 문서: <a href="{href}">{title}</a>. {summary}</p>\n'
            updated=updated.replace("  <footer>","  "+anchor+"  <footer>",1)
            assert href in updated
            html.write_text(updated,"utf8")
    subprocess.run([sys.executable,str(script)],check=True)
    catalog=ROOT/"scripts/catalog.py"
    text=catalog.read_text("utf8")
    if f'"{slug}"' not in text:
        row=(title,sub,"",slug,stage,summary,day,tags)
        text=text.replace("DOCS = [","DOCS = [\n    "+repr(row).replace("'",'"')+",",1)
        catalog.write_text(text,"utf8")
    media=PAGES/"media/vision"/slug
    for k in ("overview.mp4","overview.preview.jpg","ko.vtt","script.txt"):
        assert (media/k).stat().st_size>0,k
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(media/"overview.mp4")]))
    assert duration>=60
    cpath=ROOT/"scripts/vision-reels/candidates/catalog.json"
    episodes=json.loads(cpath.read_text("utf8"))
    episodes=[e for e in episodes if e["document"]!=slug]
    episodes.append(dict(kind="lesson",document=slug,topic=topic,title=title+" · "+sub,
                         file=slug+"/overview.mp4",duration=f"{round(duration)//60}:{round(duration)%60:02}",method="논문 수치와 설명용 도식 · Pillow/FFmpeg · Supertonic 3 F2 한국어 해설",
                         preview=True,transcript=True))
    if slug == "code-as-pixels":
        episodes[-1].update(method="타이머의 코드 초안·차이 마스크·원본 합성을 계산 도식으로 보여 줍니다. Supertonic 3 한국어 F2 해설.",
                            sourceUrl="https://arxiv.org/html/2612.17346v1")
    if slug == "unwsp":
        import hashlib
        blob = (media / "overview.mp4").read_bytes()
        revision = hashlib.sha1(b"blob " + str(len(blob)).encode() + b"\x00" + blob).hexdigest()[:10]
        episodes[-1].update(method="3D 자전거와 오토바이로 두 편집 방식을 비교합니다. 2차원 계산과 논문 결과를 구분해 Supertonic 3 한국어 F2로 해설했습니다.", revision=revision,
                            duration=f"{round(duration)//60}분 {round(duration)%60:02}초",
                            sourceUrl="https://arxiv.org/html/2612.16657v1")
    cpath.write_text(json.dumps(episodes,ensure_ascii=False,indent=2)+"\n","utf8")
    (ROOT/"recommendation.json").write_text(json.dumps(dict(date=day,slug=slug,title=title,reason=reason),ensure_ascii=False,indent=2)+"\n","utf8")
    print(slug,duration)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("slug",choices=INFO)
    p.add_argument("day")
    a=p.parse_args()
    register(a.slug,a.day)
