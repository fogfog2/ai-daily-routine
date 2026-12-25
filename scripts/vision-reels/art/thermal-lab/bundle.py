"""Portable review page. Inline the simulation and caption text for offline playback."""

import json
import sys
from html import escape
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PAGES = ROOT / "ai-concepts"
RUNTIME = ROOT / "video-runtime/thermal-lab"
TOPICS = json.loads((HERE / "topics.json").read_text("utf8"))
sys.path.insert(0, str(HERE.parents[2] / "docs"))
from thermal_lab import thermal_section

HEADER = """<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Concepts 68–70편 · 열 센서판 실험</title>
<style>
:root{--rule:#31425a;--rule-strong:#52647c;color-scheme:dark}
*{box-sizing:border-box}
body{background:#08111e;color:#e3edf8;font:17px/1.72 "Noto Sans KR","Malgun Gothic",sans-serif;word-break:keep-all;margin:0}
main{margin:auto;max-width:1140px;padding:0 5vw 5rem}
header{padding:3rem 0 1.8rem}
header strong,.n{font:700 1rem/1.3 Consolas,monospace;color:#74e5d0}
h1{font-size:clamp(2rem,5vw,3.4rem);margin:.5rem 0}
p{color:#b6c9df}
a{color:#96e6d9;text-underline-offset:4px}
nav{display:flex;gap:.7rem;flex-wrap:wrap}
nav a{padding:.5rem .85rem;border:1px solid var(--rule-strong);border-radius:6px;text-decoration:none;font-size:.95rem}
nav a:hover,.th-files a:hover{background:#182b45}
article{border-top:1px solid var(--rule);padding:2rem 0;display:grid;grid-template-columns:minmax(270px,40%) minmax(0,1fr);gap:clamp(1rem,4vw,4rem)}
aside{align-self:start;position:sticky;top:1rem}
video{display:block;width:100%;height:auto;max-height:84vh;aspect-ratio:9/16;background:#050910;border-radius:10px}
h2{font-size:clamp(1.35rem,3vw,2rem);line-height:1.46;margin:0}
.n{display:block;margin-bottom:.6rem}
.th-stage{border:1px solid var(--rule)}
.th-files a{text-decoration:none}
@media(max-width:720px){article{display:block}aside{position:static;margin:0 auto 1.5rem;width:min(100%,370px)}header{padding-top:2rem}}
</style></head><body><main>
<header><strong>AI CONCEPTS　/　68 – 70</strong><h1>열 센서판 실험</h1>
<p>같은 9 × 9 센서판으로 잡음 제거, 압축 복원, 생성을 비교합니다. 세 편 모두 가상의 온도 지도로 실험했습니다.</p><nav>"""
FOOTER = """<script>
document.querySelectorAll('video').forEach(v=>v.addEventListener('play',()=>{
  document.querySelectorAll('video').forEach(w=>{if(v!==w)w.pause()});
}));
</script></main></body></html>"""


def build_page(prefix):
    source = HEADER
    for n, t in TOPICS.items():
        source += f'<a href="#ep-{n}">{n}　{t["topic"]}</a>'
    source += "</nav></header>"
    for n, t in TOPICS.items():
        media = prefix + t["folder"]
        captions = json.dumps(
            (PAGES / "media/vision" / t["folder"] / "ko.vtt").read_text("utf8"),
            ensure_ascii=False,
        )
        section = thermal_section(int(n)).replace("../media/vision/" + t["folder"], media)
        section = section.replace(
            "document.querySelector('.thermal')",
            "document.currentScript.closest('.thermal')",
        )
        for token in ("th-range", "th-out", "experiment", "downloads"):
            section = (
                section.replace('id="' + token + '"', f'id="{token}-{n}"')
                .replace('for="' + token + '"', f'for="{token}-{n}"')
                .replace("#" + token, "#" + token + "-" + n)
            )
        section = section.replace(
            "실험 " + n + "</span>", n + "편　·　" + t["topic"] + "</span>"
        )
        source += f"""<article id="ep-{n}"><aside>
        <video controls playsinline preload="none" aria-label="{escape(t["title"])}" poster="{media}/overview.preview.jpg" src="{media}/overview.mp4">
        <track label="한국어" kind="captions" srclang="ko"></video>
        <script>document.currentScript.previousElementSibling.querySelector('track').src =
          URL.createObjectURL(new Blob([{captions}],{{type:'text/vtt'}}))</script>
        </aside>{section}</article>"""
    return source + FOOTER


if __name__ == "__main__":
    (RUNTIME / "index.html").write_text(
        build_page("../../ai-concepts/media/vision/"), "utf8"
    )
    package = RUNTIME / "AI-Concepts-68-70.zip"
    with ZipFile(package, "w") as z:
        z.writestr("index.html", build_page(""))
        for t in TOPICS.values():
            for filename in [
                "overview.mp4",
                "overview.preview.jpg",
                "ko.vtt",
                "script.txt",
                "guide.pdf",
                "experiment.zip",
                "figure-1.png",
                "figure-2.png",
                "figure-3.png",
            ]:
                f = Path(t["folder"]) / filename
                z.write(PAGES / "media/vision" / f, f.as_posix())
    with ZipFile(package) as z:
        assert len(z.namelist()) == 28 and z.testzip() is None
        assert not any(
            s in z.read("index.html")
            for s in [b"file://", b":\\", b"../../", b"/Users/"]
        )
        print(package.name, package.stat().st_size)

