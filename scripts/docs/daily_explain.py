"""Shared frame and accessible controls for AI Daily research explainers."""

import json
import build
from gen_sensor_lab import DARK, LIGHT, plate

STYLE = """
<style>
#trial{padding:clamp(12px,3vw,28px);background:var(--panel);border:1px solid var(--rule);border-radius:18px;margin:20px auto}
#trial .switch{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 18px}
#trial button{color:var(--ink);border:1px solid var(--rule-strong);background:var(--paper);border-radius:9px;font:inherit;font-size:15px;padding:8px 12px;cursor:pointer}
#trial button[aria-pressed=true]{background:var(--accent);color:var(--paper);border-color:var(--accent);font-weight:bold}
#trial button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
#trial strong{display:block;font-size:clamp(22px,3.4vw,32px);line-height:1.45;color:var(--accent)}
#trial p{font-size:16px;line-height:1.65;margin:10px 0}
#trial small{display:block;font-size:14px;line-height:1.55;margin:10px 0 18px;color:var(--ink-soft)}
#trial .pair{display:grid;grid-template-columns:1fr 1fr;gap:14px;text-align:center}
#trial .pair>div{min-width:0}
#trial svg{display:block;width:100%;height:auto}
#trial input[type=range]{width:100%;accent-color:var(--accent);margin:16px 0}
</style>
"""


def publish(pages, base, lead, spec, chapters, lab, extra=None):
    m = json.loads((base / "lesson.json").read_text("utf8"))
    slug = m["slug"]
    url = "../media/vision/" + slug
    demo = lab.replace("__DATA__", (base / "probe.json").read_text("utf8")).replace(
        "__MEDIA__", url
    )
    body = ""
    for i, (title, opening, desc, cap, tail) in enumerate(chapters, 1):
        attr = ' id="experiment"' if i == 3 else ""
        body += f'<section{attr}><h2><span class="n">0{i}</span> {title}</h2>\n<p>{opening}</p>\n'
        if i == 3:
            body += STYLE + demo
        if i <= 3:
            body += plate(slug, i, desc, cap)
        if tail:
            body += "<p>" + tail + "</p>\n"
        body += "</section>\n"
    body += f"""
<section id="downloads"><h2><span class="n">05</span> 본편과 실험 자료</h2>
<p><a href="{url}/overview.mp4" download>본편 MP4</a> · <a href="{url}/ko.vtt" download>한국어 자막</a> · <a href="{url}/script.txt" download>시간표 대본</a></p>
<p><a href="{url}/notes.pdf" download>도판과 해설 PDF</a> · <a href="{url}/experiment.zip" download>실험 코드와 측정값 ZIP</a></p>
</section>
"""
    reading = [
        f'<a href="https://arxiv.org/abs/{m["arxiv"]}">{m["paper"]}</a> · 사전 공개 논문',
        f'<a href="https://arxiv.org/html/{m["arxiv"]}v1#{m["table"]}">{m["tableTitle"]}</a>',
    ] + (extra or [])
    build.OUT_DIR = pages / "docs"
    return build.write(
        slug + ".html",
        title=m["name"] + " — " + m["question"],
        eyebrow=f"AI DAILY    /    {m['n']}편    /    {m['day']}",
        h1=m["name"],
        subtitle=m["question"],
        dek=lead,
        spec=spec,
        body=body,
        reading=reading,
        light=LIGHT,
        dark=DARK,
        date=m["date"],
    )
