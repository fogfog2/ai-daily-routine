"""Korean lesson on the sensor experiment series."""

import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import write

ASSETS = HERE.parent / "vision-reels/art/sensor-lab"
MEDIA = "../media/vision"
LIGHT = dict(
    paper="#f7f8f5",
    panel="#eaf0ef",
    ink="#142d3c",
    **{
        "ink-soft": "#405969",
        "ink-faint": "#596d77",
        "rule": "#cbd8d6",
        "rule-strong": "#91aba9",
        "accent": "#006b66",
        "accent-fill": "#daeeeb",
        "accent-line": "#17867e",
        "muted": "#708683",
        "muted-fill": "#e3ebe8",
        "warn": "#b44621",
    },
)
DARK = dict(
    paper="#0d202b",
    panel="#132d3b",
    ink="#ebf5f3",
    **{
        "ink-soft": "#c5d8db",
        "ink-faint": "#a1bbc4",
        "rule": "#31505a",
        "rule-strong": "#5a818a",
        "accent": "#6fe0d1",
        "accent-fill": "#1e453f",
        "accent-line": "#57c1b4",
        "muted": "#94a8a4",
        "muted-fill": "#1f3a45",
        "warn": "#ffb48b",
    },
)


def plate(slug, n, alt, caption):
    url = f"{MEDIA}/{slug}/figure-{n}.png"
    return f'''<figure>
<a href="{url}"><img width="3000" height="1750" loading="lazy" src="{url}" alt="{alt}" style="display:block;width:100%;height:auto"></a>
<figcaption><span class="tag">FIG. 0{n}</span>{caption}　<a href="{url}" download>원본 PNG</a></figcaption>
</figure>'''


def probe(n, m, g):
    buttons = "".join(
        f'<button type="button" aria-pressed="{str(j == 1).lower()}">{escape(t)}</button>'
        for j, t in enumerate(m["names"])
    )
    meta = {
        "no": n,
        **{
            key: m[key]
            for key in ("bounds", "xlabel", "ylabel", "metric", "unit", "precision")
        },
    }
    prompt = g[7].replace("전후를 확대해", "전후에서")
    if n == 61:
        prompt += " 그래프는 첫 시험 기록을, 수치는 시험 기록 전체의 결과를 보여 준다."
    if n == 66:
        prompt += " 그래프는 첫 시험 하중을, 수치는 시험 하중 전체의 결과를 보여 준다."
    fields = {
        "SOURCE": f"{MEDIA}/{m['slug']}/samples.json",
        "BUTTONS": buttons,
        "TITLE": escape(f"{m['topic']} · {m['xlabel']}에 따른 {m['ylabel']}"),
        "AXIS": "기록 선택"
        if n in (62, 64)
        else "시각 선택"
        if n in (58, 65)
        else "지점 선택",
        "HINT": escape(prompt),
        "META": json.dumps(meta, ensure_ascii=False, separators=(",", ":")),
    }
    html = (ASSETS / "probe.html").read_text("utf8")
    for key, text in fields.items():
        html = html.replace(f"__{key}__", text)
    return html


def article(n, m, g, scores):
    slug = m["slug"]
    url = f"{MEDIA}/{slug}"
    rows = "".join(
        f"<tr><td>{escape(t)}</td><td>{v:.{m['precision']}f}{m['unit']}</td></tr>"
        for t, v in zip(m["names"], scores, strict=True)
    )
    compare = " · ".join(m["names"])
    steps = " → ".join(m["steps"].split("|"))
    body = f"""
<section>
<h2><span class="n">01</span> {escape(g[6])}</h2>
<p>{escape(g[0])}</p>
{plate(slug, 1, escape(m["rig"] + " 모식도와 " + g[6]), "합성 실험의 입력과 기준 자료. 장치의 형상과 변위는 알아보기 쉽도록 일부 확대했다.")}
</section>
<section>
<h2><span class="n">02</span> {escape(m["topic"])}의 계산 과정</h2>
<p><strong>{escape(steps)}</strong></p>
<p>{escape(g[1])}</p>
<p>{escape(g[2])}</p>
{plate(slug, 2, escape(compare + " 조건별 비교 그래프"), escape(compare))}
</section>
<section id="experiment">
<h2><span class="n">03</span> 조건을 바꿔 비교하기</h2>
<p>세 조건 중 하나를 고르고 그래프를 누르거나 아래 슬라이더를 움직이면 해당 지점의 값을 읽을 수 있다. 영상에 사용한 실험 결과를 불러온다.</p>
{probe(n, m, g)}
<p>{escape(g[3])}</p>
</section>
<section>
<h2><span class="n">04</span> {escape(m["metric"])} 비교와 해석</h2>
<p>{escape(g[5])}</p>
<div class="scroller"><table class="data" style="width:100%"><thead><tr><th scope="col">실험 조건</th><th scope="col">{escape(m["metric"])}</th></tr></thead><tbody>{rows}</tbody></table></div>
{plate(slug, 3, escape(m["metric"] + " 평가 결과"), "왼쪽은 계산 과정, 오른쪽은 세 조건의 평가 결과다.")}
<div class="note"><strong>해석할 때 주의할 점</strong><p>{escape(g[4])}</p></div>
</section>
<section id="downloads">
<h2><span class="n">05</span> 도판과 실험 자료</h2>
<p>모든 수치는 합성 자료로 수행한 이번 실험에서 얻었다. 실제 장비의 성능을 나타내지 않는다. 각 도판을 누르면 원본 크기로 볼 수 있다.</p>
<ul>
<li><a href="{url}/notes.pdf">해설과 도판 PDF</a> · 실험 설계, 결과, 해석을 3쪽으로 정리했다.</li>
<li><a href="{url}/experiment.zip" download>재현 자료 ZIP</a> · 실행 안내, 파이썬 코드, 원자료, 비교표와 계산 결과를 담았다.</li>
<li><a href="{url}/overview.mp4" download>본편 MP4</a> · <a href="{url}/ko.vtt" download>한국어 자막</a> · <a href="{url}/script.txt">해설 대본</a></li>
</ul>
</section>
"""
    reading = [
        f'<a href="{m["paper"]}">{escape(m["author"])}</a>',
        f'<a href="{m["code"]}">{escape(m["library"])}</a>',
    ]
    if n == 67:
        reading.append(
            '<a href="https://arxiv.org/abs/2107.07511">Angelopoulos &amp; Bates · A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification</a>'
        )
    reading.append(
        '<a href="../videos.html?series=58-67">58–67편 모아보기</a> · 센서 기록으로 살펴보는 예측과 불확실성.'
    )
    write(
        f"{slug}.html",
        title=m["topic"] + " — " + m["title"],
        eyebrow=f"{n}편 · {m['en']} · 2026-12-12",
        h1=m["topic"],
        subtitle=m["title"],
        dek=escape(m["method"]),
        spec=[
            ("실험 장치", m["rig"]),
            ("가로축", m["xlabel"]),
            ("세로축", m["ylabel"]),
            ("평가", m["metric"]),
        ],
        body=body,
        reading=reading,
        light=LIGHT,
        dark=DARK,
        date="2026-12-12",
    )


if __name__ == "__main__":
    topics, guides, results = [
        json.loads((ASSETS / f"{name}.json").read_text("utf8"))
        for name in ("topics", "guides", "scores")
    ]
    for k, m in topics.items():
        article(int(k), m, guides[k], results[k])
