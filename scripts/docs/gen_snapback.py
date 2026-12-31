"""Generate the companion lesson and replay the same six synthetic measurements."""

import json
import sys
from pathlib import Path
import build
from gen_sensor_lab import DARK, LIGHT, plate

SLUG = "snapback-depth"
BASE = Path(__file__).resolve().parents[1] / "vision-reels/art" / SLUG
INTERACTIVE = """
<style>
#depthLab{padding:clamp(12px,3vw,28px);background:var(--panel);border:1px solid var(--rule);border-radius:18px;margin:20px auto}
#depthLab .switch{display:flex;gap:6px;flex-wrap:wrap;margin:14px 0 20px}
#depthLab button{color:var(--ink);border:1px solid var(--rule-strong);background:var(--paper);border-radius:9px;font:inherit;font-size:15px;padding:8px 12px;cursor:pointer}
#depthLab button[aria-pressed=true]{background:var(--accent);color:var(--paper);border-color:var(--accent);font-weight:bold}
#depthLab svg{display:block;width:100%;border-radius:12px;background:#091725;max-height:510px}
#depthLab text{font:600 27px system-ui,sans-serif;fill:#f7f8f6;text-anchor:middle}
#depthLab strong{display:block;font-size:clamp(24px,3.5vw,34px);line-height:1.45;color:var(--accent)}
#depthLab p{font-size:16px;line-height:1.65;margin:10px 0}
#depthLab small{display:block;font-size:14px;line-height:1.55;margin:10px 0 18px;color:var(--ink-soft)}
#depthLab button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
</style>
<div id="depthLab">
<b>색 경계의 위치</b>
<div role="group" aria-label="비교 조건" class="switch">
<button data-case="0" aria-pressed="true">흐린 원본</button>
<button data-case="1" aria-pressed="false">왼쪽 2칸</button>
<button data-case="2" aria-pressed="false">왼쪽 1칸</button>
<button data-case="3" aria-pressed="false">일치</button>
<button data-case="4" aria-pressed="false">오른쪽 1칸</button>
<button data-case="5" aria-pressed="false">오른쪽 2칸</button>
</div>
<svg viewBox="0 0 720 480" role="img" aria-label="여덟 칸의 정답과 예상 거리" xmlns="http://www.w3.org/2000/svg"></svg>
<small>빈 원은 실제 위치, 작은 점은 추정 위치입니다. 두 위치가 다르면 선으로 이었습니다. 윗줄의 주황색과 파란색은 사진 속 색을 나타냅니다.</small>
<div aria-live="polite" aria-atomic="true"><strong></strong><p class="detail"></p><p class="interpret"></p></div>
</div>
<script>
(()=>{
 const lab=document.getElementById('depthLab'), data=__PROBE__, graph=lab.querySelector("svg");
 const render=idx=>{
    const v=data.cases[idx], cut=4+(v.offset||0);
    lab.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===idx)));
    const y=d=>151+(d-40)*5.5;
    let parts=['<text x="61" y="64">칸</text>'];
    [40,80].forEach(d=>parts.push('<text x="64" y="'+(y(d)+9)+'">'+d+'</text><path d="M110 '+y(d)+' H690" stroke="#385267" stroke-width="3"/>'));
    parts.push('<text x="64" y="445">cm</text>');
    for(let k=0;k<8;k++){
       const x=142+73*k, t=y(data.truth[k]), p=y(v.depth[k]), c=t===p?'#4ae1c0':'#ffa27b';
       parts.push('<rect x="'+(x-32)+'" y="23" width="64" height="60" rx="8" fill="'+(k<cut?'#87400b':'#14547d')+'"/><text x="'+x+'" y="63">'+(k+1)+'</text>');
       parts.push('<line x1="'+x+'" x2="'+x+'" y1="'+t+'" y2="'+p+'" stroke="'+c+'" stroke-width="5"/><circle cx="'+x+'" cy="'+t+'" r="17" fill="#091725" stroke="#fff" stroke-width="3"/><circle cx="'+x+'" cy="'+p+'" r="10" fill="'+c+'"/><text x="'+x+'" y="445">'+v.depth[k]+'</text>');
    }
    graph.innerHTML=parts.join('');
    graph.setAttribute('aria-label','1번부터 8번까지 추정 거리 '+v.depth.join(', ')+' 센티미터. 실제 거리는 앞 네 칸 40, 뒤 네 칸 80 센티미터.');
    lab.querySelector("strong").textContent='평균 오차 '+v.mae+' cm';
    lab.querySelector('.detail').textContent='오차의 합 '+v.total+' cm ÷ 8칸 · 허공에 뜬 점 '+v.floating+'개';
    const wrong=v.absolute.map((e,i)=>e>0?(i+1)+'번':'').filter(Boolean).join('과 ');
    lab.querySelector('.interpret').textContent=idx===0?'4번 칸은 오렌지보다 12 cm 뒤에 있습니다. ‘일치’를 눌러 이 점이 어디로 가는지 보세요.':v.offset===0?'모든 점이 제자리에 있습니다. 이제 ‘오른쪽 1칸’을 눌러 보세요.':wrong+' 칸이 '+(v.offset>0?'벽에서 오렌지로':'오렌지에서 벽으로')+' 잘못 옮겨졌습니다. 선은 더 선명해졌지만 흐린 원본보다 평균 오차가 '+(v.mae-data.cases[0].mae)+' cm 더 큽니다.';
 };
 lab.querySelectorAll('button').forEach((b,i)=>b.addEventListener('click',()=>render(i)));render(0);
})();
</script>"""


def generate(pages):
    url = "../media/vision/" + SLUG
    probe = json.loads((BASE / "probe.json").read_text("utf8"))
    demo = INTERACTIVE.replace("__PROBE__", json.dumps(probe, separators=(",", ":")))
    body = f"""
<section><h2><span class="n">01</span> 껍질 끝에서 멈춘 점</h2>
<p>오렌지 단면이 카메라에서 40 cm 떨어져 있고 뒤쪽 벽은 80 cm 거리에 있다고 하자. 사진의 각 점에 거리를 붙이면 물체의 모양을 입체로 볼 수 있다. 그런데 정면에서 껍질에 있던 점 하나가 옆에서 보면 허공에 떠 있다.</p>
{plate(SLUG, 1, "가로 여덟 칸의 정면도와 오렌지와 벽 사이에 떠 있는 점의 측면도", "직교 투영으로 만든 합성 장면이다. 두 평면의 경계를 지나가는 한 줄만 비교한다.")}
<p>4번 칸은 오렌지의 마지막 칸이다. 주변 다섯 칸의 거리는 40, 40, 40, 80, 80 cm다. 여기에 차례로 10%, 20%, 40%, 20%, 10%의 비중을 주면 오렌지 70%, 벽 30%가 섞인다. 계산 결과는 <b>40 × 0.7 + 80 × 0.3 = 52 cm</b>다. 실제 껍질보다 12 cm 뒤다.</p>
</section>
<section><h2><span class="n">02</span> SnapBack은 어떤 값을 바꿀까?</h2>
<p>중앙대 연구진이 발표한 SnapBack은 사진과 기본 모델의 깊이 지도를 받아 더 세밀한 깊이 지도를 만드는 연구다. 기본 깊이 모델과 사진의 특징을 뽑는 DINOv3는 고정한다. 별도의 보정망이 사진과 특징, 깊이를 함께 보고 각 점의 거리를 얼마나 수정할지 학습한다.</p>
{plate(SLUG, 2, "오렌지 사진과 흐린 깊이 지도로부터 경계를 보정하는 과정", "논문 3절의 원리도다. 밝은 원은 가까운 면이며 오른쪽은 보정 목표를 그린 예시다.")}
<p>보정망은 거리를 로그로 바꾼 뒤 중앙값을 뺀 값으로부터 수정량을 구한다. 지도를 확대할 때는 이웃한 값들을 얼마나 섞을지 정하고, 주변 어느 위치에서 값을 다시 읽어 얼마나 반영할지도 정한다. 마지막에는 경계에서 멀어질수록 기본 지도의 비중을 높인다. 원래 잘 맞는 넓은 면까지 달라지는 일을 줄이려는 설계다.</p>
</section>
<section id="experiment"><h2><span class="n">03</span> 색 경계를 한 칸만 옮기면</h2>
<p>여기서는 학습 없이 색 경계의 왼쪽에 맨 앞 칸의 거리, 오른쪽에 맨 끝 칸의 거리를 복사한다. 오렌지의 위치를 고정하고 벽에 주황색 띠를 그렸다고 생각해 보자. 먼저 <b>일치</b>를 누르고 <b>오른쪽 1칸</b>을 눌러 5번 칸을 비교한다.</p>
{demo}
{plate(SLUG, 3, "흐린 지도와 색 경계가 맞을 때, 한 칸 어긋날 때의 평균 절대 오차", "여덟 칸의 절대 오차를 합쳐 8로 나눈다. 한 장면에서 같은 여덟 칸을 반복해 비교했다.")}
<p>흐린 지도에서는 네 칸이 4, 12, 12, 4 cm씩 틀린다. 평균은 4 cm다. 색 경계가 오른쪽으로 한 칸 밀리면 오차가 5번 한 곳에 몰린다. 벽을 오렌지로 보아 40 cm나 틀리고 평균은 5 cm가 된다. 과일 선별 로봇이 가장자리를 집는다면 윤곽과 함께 그 점의 실제 거리도 확인해야 하는 이유다.</p></section>
<section><h2><span class="n">04</span> 연구진이 실제로 측정한 값</h2>
<p>사전 공개 논문 4.2절에서 360p 입력을 쓴 VGGT의 경계 F1은 <b>6.5에서 21.9로</b> 올랐다. 경계 F1은 찾아낸 경계가 얼마나 정확한지와 실제 경계를 얼마나 빠짐없이 찾았는지를 함께 반영한다. 다섯 데이터셋을 평균한 지표로 높을수록 좋다.</p>
<p>위의 오렌지 실험은 색에만 의존하는 단순 규칙의 한계를 보여 준다. SnapBack을 직접 실행하거나 과일 선별 장비를 시험하지 않았다. 제품 카메라에서의 거리 오차와 처리 시간은 별도로 측정해야 한다.</p>
<p>함께 보기 · <a href="qwen-iterative-edit.html">78편에서 도장 밖의 픽셀 변화 확인하기</a></p></section>
<section id="downloads"><h2><span class="n">05</span> 본편과 실험 자료</h2>
<p><a href="{url}/overview.mp4" download>본편 MP4</a> · <a href="{url}/ko.vtt" download>한국어 자막</a> · <a href="{url}/script.txt" download>시간표 대본</a></p>
<p><a href="{url}/notes.pdf" download>도판과 해설 PDF</a> · <a href="{url}/experiment.zip" download>계산 코드와 측정값 ZIP</a></p>
<p>ZIP에는 가중치와 여덟 칸의 정답, 여섯 조건의 결과, 재실행 안내를 담았다. 두 끝에서는 끝값을 반복해 가장자리를 처리했다.</p></section>
"""
    reading = [
        '<a href="https://arxiv.org/abs/2612.47022">Donghun Ryu, Seokhyun Kim, Minhyeok Lee · SnapBack: Sharp Object Boundaries without Retraining the Depth Model</a> · 2026년 12월 29일 사전 공개 논문',
        '<a href="https://arxiv.org/html/2612.47022v1#S3">논문 3절 · 보정과 확대 방법</a>',
        '<a href="https://arxiv.org/html/2612.47022v1#S4.SS2">논문 4.2절 · 모델과 해상도별 비교</a>',
    ]
    build.OUT_DIR = pages / "docs"
    return build.write(
        SLUG + ".html",
        title="SnapBack 깊이 경계 보정 — 허공에 뜬 점",
        eyebrow="AI DAILY    /    79편    /    2026.12.29",
        h1="SnapBack 깊이 경계 보정",
        subtitle="오렌지 껍질 끝의 점은 왜 허공에 뜰까?",
        dek="정면에서 껍질에 붙어 보이는 점을 옆에서 살펴본다. 오렌지와 벽의 거리를 구별하는 여덟 칸 실험으로, 또렷해진 경계가 언제 더 큰 오차를 만드는지 확인한다.",
        spec=[
            ("입력", "사진과 깊이"),
            ("대상", "경계 8칸"),
            ("변수", "색 경계 위치"),
            ("측정", "평균 절대 오차"),
        ],
        body=body,
        reading=reading,
        light=LIGHT,
        dark=DARK,
        date="2026-12-31",
    )


if __name__ == "__main__":
    generate(Path(sys.argv[1]).resolve())
