"""Generate episodes 71–75 with self-contained, keyboard-accessible comparisons."""

import json
import sys
from html import escape
from pathlib import Path
import build
from gen_sensor_lab import LIGHT, DARK, plate

ASSETS = Path(__file__).resolve().parents[1] / "vision-reels/art/produce-lab"


def article(n, m):
    slug = m["slug"]
    url = "../media/vision/" + slug
    rows = json.loads((ASSETS / f"probe-{n}.json").read_text("utf8"))
    images = []
    buttons = []
    data = []
    for j, r in enumerate(rows):
        name = escape(r["condition"])
        images.append(
            f'<img src="{url}/{r["file"]}" alt="{name}에서 비교한 위치" width="720" height="720" {"" if not j else "hidden"}>'
        )
        buttons.append(
            f'<button type="button" aria-pressed="{str(j == 0).lower()}">{name}</button>'
        )
        data.append(
            f'<tr><th scope="row">{name}</th><td>{r["value"]}</td><td>{r["detail"]}</td></tr>'
        )
    variable = m["variable"]
    metric = m["metric"]
    sample = [
        "기준 조각 1개",
        "원본 점 32개",
        "후보 400쌍",
        "후보 400쌍",
        "원본 점 32개",
    ][n - 71]
    judgement = [
        "기준 조각의 중심과 검출 중심 사이의 거리를 잰다. 3픽셀 이내를 성공으로 표시했다.",
        "표준편차 σ를 픽셀 단위로 바꾼다. 원본 점마다 3픽셀 안에 새 검출점이 있는지 센다.",
        "실제 회전 위치와 3픽셀 넘게 떨어진 쌍을 오연결로 센다. 비율을 바꿔도 후보의 좌표는 고정된다.",
        "같은 400쌍에서 모형을 다시 추정한다. 채택된 쌍 중 실제 회전 위치에서 3픽셀보다 멀리 떨어진 쌍을 센다.",
        "32픽셀 수평 이동 후 추적기가 유효하다고 판단하고 위치 오차도 3픽셀 안인 점을 센다.",
    ][n - 71]
    body = f"""
<section><h2><span class="n">01</span> 어떤 점을 다시 찾을까?</h2>
<p>딸기 한 장의 사진에서 같은 표면 위치를 찾는다. 원본의 중앙 정사각형을 480 × 480픽셀로 줄였다. 입력은 흑백이고 표시용 사진에는 색을 남겼다. 실제 과일을 다시 촬영한 결과와는 차이가 있다.</p>
{plate(slug, 1, m["title"], "노란 원은 원래 점 또는 그 점을 옮긴 정답이다. 파란 십자는 계산으로 찾은 위치다.")}
</section>
<section><h2><span class="n">02</span> {m["topic"]}의 계산 과정</h2>
<p>{m["theory"]}</p>
{plate(slug, 2, "계산 과정", "사진 속 좌표와 중간 계산을 본편과 같은 실험에서 가져왔다.")}
</section>
<section id="experiment"><h2><span class="n">03</span> {variable} 바꿔 보기</h2>
<p>{judgement} 아래에서 한 점의 오차와 전체 결과를 함께 확인해 보자.</p>
<style>
#fruit-test {{background:var(--panel);padding:clamp(14px,3vw,26px);border:1px solid var(--rule);border-radius:14px}}
#fruit-test .pair {{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;align-items:center}}
#fruit-test button {{font:inherit;font-weight:bold;color:var(--ink);background:var(--paper);border:1px solid var(--rule-strong);padding:9px 13px;border-radius:8px;cursor:pointer}}
#fruit-test [aria-pressed="true"] {{color:var(--paper);background:var(--accent);border-color:var(--accent)}}
#fruit-test img {{width:100%;height:auto;border-radius:6px}} #fruit-test [hidden] {{display:none}}
#fruit-test .options {{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:20px}}
#fruit-test strong {{display:block;font-size:2rem;line-height:1.35;color:var(--accent)}}
#fruit-test p {{font-size:1rem;margin:10px 0}}
@media(max-width:600px){{#fruit-test .pair {{grid-template-columns:1fr;gap:4px}}}}
</style>
<div id="fruit-test">
<div class="options" role="group" aria-label="{variable}">{"".join(buttons)}</div>
<div class="pair"><div>{"".join(images)}</div>
<div aria-live="polite"><p>{metric}</p><strong>{rows[0]["value"]}</strong>
<p class="details">{rows[0]["detail"]}</p><p class="point">{rows[0]["point"]}</p>
<p>노란 원은 정답, 파란 십자는 계산한 위치다.</p></div></div></div>
<script>
(() => {{
 const root=document.getElementById("fruit-test"), rows={json.dumps(rows, ensure_ascii=False)};
 const buttons=root.querySelectorAll("button"), images=root.querySelectorAll("img");
 buttons.forEach((button,i)=>button.addEventListener("click",()=>{{
    buttons.forEach((b,j)=>{{b.setAttribute("aria-pressed",String(i===j));images[j].hidden=i!==j}});
    root.querySelector("strong").textContent=rows[i].value;
    root.querySelector(".details").textContent=rows[i].detail;
    root.querySelector(".point").textContent=rows[i].point;
 }}));
}})();
</script>
<div class="scroller"><table class="data" style="width:100%"><thead><tr><th>{variable}</th><th>{metric}</th><th>보조 지표</th></tr></thead><tbody>{"".join(data)}</tbody></table></div>
</section>
<section><h2><span class="n">04</span> 어디까지 믿을 수 있을까?</h2>
<p>{m["limit"]}</p>
{plate(slug, 3, metric + " 비교", "같은 사진을 네 조건에서 계산했다. 각 조건은 별도로 촬영한 표본이 아니다.")}
<p>촬영 각도에 따른 곡면 변형과 가림은 포함하지 않았다. 선별대에 적용하려면 여러 개체와 조명에서 별도로 검증해야 한다.</p></section>
<section id="downloads"><h2><span class="n">05</span> 실험 자료</h2>
<p><a href="{url}/notes.pdf" download>도판과 해설 PDF</a> · <a href="{url}/experiment.zip" download>실험 코드·사진·측정값 ZIP</a></p>
<p><a href="{url}/overview.mp4" download>본편 MP4</a> · <a href="{url}/ko.vtt" download>한국어 자막</a> · <a href="{url}/script.txt">해설 대본</a></p>
<p>ZIP에 연속 실험 5편을 함께 담았다. 압축을 풀고 README.md에 따라 실행한 뒤 results.json의 {n}번 항목에서 이 편의 원본 좌표와 오차를 확인할 수 있다.</p>
</section>
"""
    reading = [
        f'<a href="{m["paper"]}">{escape(m["author"])}</a>',
        f'<a href="{m["code"]}">OpenCV 구현</a>',
        '<a href="https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg">Scott Bauer · USDA ARS K9188-1</a> · 공개 사진을 자르고 크기와 방향을 바꿔 사용했다.',
        '<a href="../videos.html?series=71-75">딸기 표면 실험 5편 모아보기</a>',
    ]
    if n == 73:
        reading.append(
            '<a href="https://www.cs.ubc.ca/~lowe/papers/ijcv04.pdf">Lowe · 1·2순위 거리의 비율 검사</a> · 여기서는 ORB 부호의 해밍 거리에 적용했다.'
        )
    if n == 75:
        reading.append(
            '<a href="https://web.stanford.edu/class/cs231m/references/pyr-lucas-kanade-feature-tracker-bouget.pdf">Bouguet · 피라미드 구현</a>'
        )
    build.write(
        slug + ".html",
        title=m["topic"] + " — " + m["title"],
        eyebrow=f"{n}편 · {m['en']} · 2026-12-26",
        h1=m["topic"],
        subtitle=m["title"],
        dek=m["method"],
        spec=[
            ("입력", "사진 1장"),
            ("평가 대상", sample),
            ("바꾼 조건", variable),
            ("지표", metric),
        ],
        body=body,
        reading=reading,
        light=LIGHT,
        dark=DARK,
        date="2026-12-26",
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build.OUT_DIR = Path(sys.argv[1]).resolve() / "docs"
    for n, m in json.loads((ASSETS / "topics.json").read_text("utf8")).items():
        article(int(n), m)
