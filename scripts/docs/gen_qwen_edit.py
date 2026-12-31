"""Generate AI Daily 78, with a browser check of the saved native pixel differences."""

import json
import sys
from pathlib import Path

import build
from gen_sensor_lab import DARK, LIGHT, plate

SLUG = "qwen-iterative-edit"
BASE = Path(__file__).resolve().parents[1] / "vision-reels/art" / SLUG


def generate(pages):
    url = "../media/vision/" + SLUG
    probe = json.loads((BASE / "probe.json").read_text("utf8"))
    body = f"""
<section><h2><span class="n">01</span> 다음 요청에 무엇을 보낼까?</h2>
<p>낮의 책 축제를 야간 행사로 바꾸고, 오른쪽 위 도장 색만 바꾸고 싶다. 두 번째 요청에 낮 포스터를 넣으면 방금 만든 야경을 기준으로 편집하라는 단서가 빠진다. 그래서 첫 번째 결과를 다음 요청에 넣는다.</p>
{plate(SLUG, 1, "낮 포스터와 빨간 도장, 청록색 도장의 두 야간판", "알리바바 클라우드가 공개한 예시다. 두 번째 요청의 입력은 가운데 야간판이다.")}
<p>Qwen-Image-3.5는 한 요청에 참조 이미지 최대 10장을 받는다. 기준을 명확히 하려면 한 장만 보낸다. DashScope에서 <code>parameters.consistent_edit</code>를 <code>true</code>로 설정하고 직전 RGB 결과와 새 지시를 한 사용자 메시지에 넣는다. 이전 대화 이력은 생략한다. 투명 배경 강제 출력인 <code>force_rgba</code>와 동시에 켤 수 없다.</p>
<blockquote>오른쪽 위 도장의 배경만 청록색으로 바꾸세요. NIGHT 글자, 테두리, 포스터 본문과 시간표는 유지하세요.</blockquote>
<p>위 문장은 예시를 한국어로 풀어 쓴 지시다. 연속 편집은 다른 부분을 보존하도록 유도한다. 나머지 픽셀이 처음과 정확히 같은지 확인하려면 결과 파일을 비교해야 한다.</p></section>
<section><h2><span class="n">02</span> 한 점에서 변화량 구하기</h2>
<p>공식 가이드의 두 야간판을 원래 크기로 읽었다. 도장 속 (1320, 66)에서 빨강·초록·파랑의 변화량은 각각 148, 108, 112다. 한 채널만 바뀌어도 놓치지 않도록 세 절댓값 중 가장 큰 148을 이 점의 변화량으로 삼았다.</p>
{plate(SLUG, 2, "같은 픽셀에서 세 색의 차이를 구하는 과정", "왼쪽 위가 (0, 0)이다. 각 채널은 0부터 255까지의 정수다. 같은 파일끼리 비교한 대조군은 모든 픽셀에서 0이었다.")}
</section>
<section id="experiment"><h2><span class="n">03</span> 도장 밖은 그대로일까?</h2>
<p>화면은 오른쪽 위를 확대했다. 첫 사각형은 왼쪽 위 (1280, 32)부터 오른쪽 아래 (1503, 175)까지다. 두 좌표를 모두 포함한다. 측정을 위해 직접 정한 선이며, 편집 모델에 전달한 마스크가 아니다.</p>
<style>
#probe{{background:var(--panel);border:1px solid var(--rule);border-radius:16px;padding:clamp(12px,2.4vw,26px);margin:1.5rem 0}}
#probe .split{{display:grid;grid-template-columns:1.22fr 1fr;align-items:center;gap:24px}}
#probe .switch{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 17px}}
#probe button{{border-radius:8px;padding:8px 12px;color:var(--ink);background:var(--paper);font:inherit;font-size:15px;border:1px solid var(--rule-strong);cursor:pointer}}
#probe button[aria-pressed="true"]{{color:var(--paper);background:var(--accent);border-color:var(--accent);font-weight:700}}
#probe .map{{aspect-ratio:288/208;background:#081222;position:relative;border-radius:10px;overflow:hidden}}
#probe .map img,#probe .map canvas{{width:100%;height:100%;position:absolute;inset:0;image-rendering:pixelated}}
#probe strong{{display:block;font-size:clamp(25px,3.2vw,39px);line-height:1.4;color:var(--accent)}}
#probe p{{font-size:15px;line-height:1.6;margin:8px 0 14px}}
#probe b{{font-size:16px}} #probe small{{font-size:14px;color:var(--ink-soft)}}
#probe [hidden]{{display:none}}
@media(max-width:650px){{#probe .split{{grid-template-columns:1fr;gap:6px}}}}
</style>
<div id="probe"><div class="split"><div>
<div class="map"><img src="{url}/before.png" alt="편집 전의 빨간 도장" hidden><img src="{url}/after.png" alt="편집 후의 청록 도장"><canvas width="1152" height="832" aria-label="사각형 밖에서 기준을 초과한 픽셀"></canvas></div>
<div class="switch" role="group" aria-label="보기"><button data-mode="0">편집 전</button><button data-mode="1">편집 후</button><button data-mode="2">차이 표시</button></div>
<p>파란 선은 측정 경계다. 선 바깥에서 기준을 넘은 점만 노란색으로 표시한다.</p>
</div><div>
<b>사방에 더할 여백</b><div class="switch" role="group" aria-label="여백">{"".join(f'<button data-pad="{v}">{v} px</button>' for v in [0, 16, 32, 64])}</div>
<b>포함할 색 차이</b><div class="switch" role="group" aria-label="변화량">{"".join(f'<button data-cut="{v}">{v} 초과</button>' for v in [0, 5, 20])}</div>
<div aria-live="polite"><small>사각형 밖에서 달라진 픽셀</small><strong></strong><p class="total"></p></div>
<button id="reset-probe">처음 조건</button>
</div></div></div>
<script>
(() => {{
const root=document.getElementById('probe'),canvas=root.querySelector('canvas'),ctx=canvas.getContext('2d'),images=root.querySelectorAll('img');
const data={json.dumps(probe, separators=(",", ":"))};
let state={{mode:2,pad:0,cut:0}};
function draw(){{
 const {{mode,pad,cut}}=state;
 const selected=data.conditions.find(c=>c.pad===pad&&c.threshold===cut);
 images[0].hidden=mode!==0; images[1].hidden=mode===0;canvas.hidden=mode!==2;
 ctx.setTransform(4,0,0,4,0,0);ctx.clearRect(0,0,288,208);ctx.fillStyle='rgba(4,11,25,0.74)';ctx.fillRect(0,0,288,208);
 let count=0;ctx.fillStyle='#ffcf43';
 for(let y=0;y<208;y++)for(let x=0;x<288;x++){{
  if(data.diff[y][x]<=cut||(x>=32-pad&&x<256+pad&&y>=32-pad&&y<176+pad))continue;
  count++;ctx.fillRect(x,y,1,1)
 }}
 if(count!==selected.changed)throw Error('Measurement mismatch');
 ctx.strokeStyle='#60d8ff';ctx.lineWidth=.5;ctx.strokeRect(32-pad,32-pad,224+2*pad,144+2*pad);
 if(pad>=32){{ctx.font='bold 10px sans-serif';ctx.fillStyle='white';ctx.fillText('측정선이 확대 화면 밖에 있습니다',52,197)}}
 root.querySelector('strong').textContent=count.toLocaleString('ko-KR')+' 픽셀';
 root.querySelector('.total').textContent='전체 바깥 영역 '+selected.outside.toLocaleString('ko-KR')+'픽셀 중 '+(count/selected.outside*100).toFixed(4)+'%';
 for(const key of Object.keys(state))root.querySelectorAll('[data-'+key+']').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset[key]===state[key])));
}}
for(const key of Object.keys(state))root.querySelectorAll('[data-'+key+']').forEach(b=>b.onclick=()=>{{state[key]=+b.dataset[key];if(key!=='mode')state.mode=2;draw()}});
root.querySelector('#reset-probe').onclick=()=>{{state={{mode:2,pad:0,cut:0}};draw()}};
draw();
}})();
</script>
<p>사방 여백을 0으로 두고 기준만 바꾸면 1,581개에서 5개로 줄어든다. 차이가 5를 넘는 다섯 점은 모두 왼쪽 경계 바로 옆에 있다. 픽셀 좌표는 x가 1276부터 1279까지, y가 101 또는 102다. 5라는 값은 비교용으로 정했으며 사람이 알아채는 한계와는 다르다.</p>
{plate(SLUG, 3, "도장 밖 변화량 지도와 두 경계의 비교", "원래 기준으로 돌아와 사방에 16픽셀을 더하면 새 경계 바깥에서 달라진 점은 0개다. 파일은 같고 검사하는 영역만 달라졌다.")}
</section>
<section><h2><span class="n">04</span> 상품 사진에 적용한다면</h2>
<p>딸기 포장지의 행사 스티커를 바꿀 때는 가격, 원산지와 중량을 먼저 보존 대상으로 지정한다. 여러 번 고쳤다면 매번 최초 원본과 같은 위치를 대조한다. 글자 모양과 실제 내용도 눈으로 확인한다. 사진 크기나 구도가 달라졌다면 좌표부터 맞춰야 한다.</p>
<p>이번 분석은 공개된 PNG 한 쌍에 한정한다. 직접 모델을 호출하거나 설정을 껐을 때와 비교하지 않았다. 파일 게시 과정에서 생긴 차이도 분리할 수 없다. 모든 작업에 16픽셀 여백이 충분하다고 결론 내릴 수 없다.</p>
<p>함께 보기 · <a href="image-quality-metrics.html">같은 오차라도 다르게 보이는 이유</a> · <a href="orb-ratio-test.html">촬영 조건이 바뀌어도 같은 지점 찾기</a></p>
</section>
<section id="downloads"><h2><span class="n">05</span> 본편과 직접 계산한 자료</h2>
<p><a href="{url}/overview.mp4" download>본편 MP4</a> · <a href="{url}/ko.vtt" download>한국어 자막</a> · <a href="{url}/script.txt" download>시간표 대본</a></p>
<p><a href="{url}/notes.pdf" download>인쇄용 도판과 해설 PDF</a> · <a href="{url}/experiment.zip" download>계산 코드와 측정값 ZIP</a></p>
<p>ZIP에 두 포스터의 픽셀별 최대 차이, 측정 조건과 계산 결과를 담았다. 다시 계산할 때는 공식 예시 파일을 내려받아 동일한 파일인지 확인한다.</p></section>
"""
    reading = [
        '<a href="https://qwen.ai/blog?id=qwen-image-3.5">Qwen 팀의 모델 발표</a>',
        '<a href="https://www.alibabacloud.com/help/en/model-studio/qwen-image-edit-guide">Alibaba Cloud · 포스터 편집 예시 및 요청 코드</a>',
        '<a href="https://www.alibabacloud.com/help/en/model-studio/qwen-image-generation-and-editing-api-reference">Model Studio API · 연속 편집과 투명 배경 설정</a>',
        '<a href="https://www.alibabacloud.com/help/en/model-studio/qwen-image-3-5">Qwen-Image-3.5 모델 사양</a>',
        '<a href="https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg">딸기 사진 · Scott Bauer, USDA ARS K9188-1</a> · 상품 카드는 가상의 예시다.',
    ]
    build.OUT_DIR = pages / "docs"
    return build.write(
        SLUG + ".html",
        title="Qwen-Image-3.5 연속 편집 — 도장 밖의 변화 측정",
        eyebrow="AI DAILY    /    78편    /    2026.12.31",
        h1="Qwen-Image-3.5 연속 편집",
        subtitle="도장 색만 바꾸면 다른 픽셀은 그대로일까?",
        dek="빨간 도장을 청록색으로 바꾸자 주변의 색도 조금 달라졌다. 공개된 야간 포스터 두 장을 확대해 그 변화가 어디까지 번졌는지 직접 확인한다.",
        spec=[
            ("입력", "야간판 2장"),
            ("편집 대상", "도장 색"),
            ("측정", "RGB 차이"),
            ("변수", "여백과 기준값"),
        ],
        body=body,
        reading=reading,
        light=LIGHT,
        dark=DARK,
        date="2026-12-31",
    )


if __name__ == "__main__":
    generate(Path(sys.argv[1]).resolve())
