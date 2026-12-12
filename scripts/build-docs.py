#!/usr/bin/env python3
"""문서 페이지 후처리 — 내부 링크와 네비게이션을 붙인다.

site-pages/docs/<slug>.html 각각에:
  · 목록으로 돌아가는 링크 (없으면 추가)
  · 아티팩트 절대주소로 남아 있는 Archive 링크를 내부 경로로 치환
"""
import html as html_lib
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from catalog import DOCS
from docs.extensions import extend
from vision_reels import insert as insert_vision_reel

DOCS_DIR = pathlib.Path(__file__).parent.parent / "site-pages" / "docs"

NAV_CSS = """
<style>
  /* 목록 페이지와 같은 톤. 문서 자체의 팔레트를 건드리지 않도록
     currentColor 대신 자체 변수를 쓰고, 라이트/다크 양쪽을 정의한다. */
  .site-nav {
    --nav-bg: #f4f4f2; --nav-fg: #4d5654; --nav-line: #d5d7d3; --nav-hi: #0f6f63;
    position: sticky; top: 0; z-index: 50;
    display: flex; align-items: center; gap: .55rem;
    padding: .5rem 1.1rem;
    font: 500 .74rem/1 ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace;
    letter-spacing: .06em;
    background: var(--nav-bg);
    color: var(--nav-fg);
    border-bottom: 1px solid var(--nav-line);
  }
  @media (prefers-color-scheme: dark) {
    .site-nav { --nav-bg: #101211; --nav-fg: #9fa9a6; --nav-line: #242927; --nav-hi: #3fc9b4; }
  }
  :root[data-theme="dark"] .site-nav { --nav-bg: #101211; --nav-fg: #9fa9a6; --nav-line: #242927; --nav-hi: #3fc9b4; }
  :root[data-theme="light"] .site-nav { --nav-bg: #f4f4f2; --nav-fg: #4d5654; --nav-line: #d5d7d3; --nav-hi: #0f6f63; }
  .site-nav a { color: var(--nav-fg); text-decoration: none; }
  .site-nav a:hover, .site-nav a:focus-visible { color: var(--nav-hi); outline: none; }
  .site-nav .sep { opacity: .45; }
  .site-nav .cur { opacity: .7; }
  @media print { .site-nav { display: none; } }
</style>
"""


def nav_html(title: str) -> str:
    # catalog.py 의 제목은 평문이다(&, <, > 를 그대로 담는다).
    # 여기서 HTML 에 직접 박아 넣으므로 이 시점에 이스케이프한다.
    # 데이터에 &amp; 를 저장해 두면 JS 쪽에서 이중 이스케이프돼 '&amp;' 가 화면에 보인다.
    safe = html_lib.escape(re.sub(r"<[^>]+>", "", title), quote=False)
    return (
        f'{NAV_CSS}'
        f'<nav class="site-nav">'
        f'<a href="../index.html">← AI CONCEPTS</a>'
        f'<span class="sep">/</span>'
        f'<span class="cur">{safe}</span>'
        f'</nav>\n'
        f'<link rel="stylesheet" href="../docs-nav.css">\n'
        f'<script src="../docs-nav.js" defer></script>\n'
    )


def process(path: pathlib.Path, title: str) -> str:
    html = path.read_text(encoding="utf-8")
    original = html
    changed = []

    # 1) claude.ai Archive 절대주소 → 내부 목록
    new = re.sub(
        r'href="https://claude\.ai/code/artifact/1d524519[^"]*"',
        'href="../index.html"',
        html,
    )
    if new != html:
        changed.append("archive링크")
        html = new

    # 2) 상단 네비게이션 — 이미 있으면 통째로 교체한다(팔레트 갱신 반영)
    if 'class="site-nav"' in html:
        new = re.sub(
            r"<style>\s*/\* 목록 페이지와.*?</style>\s*<nav class=\"site-nav\">.*?</nav>\s*",
            "", html, flags=re.S)
        if new == html:  # 구버전 네비 형태
            new = re.sub(r"<style>[^<]*?\.site-nav\s*\{.*?</style>\s*<nav class=\"site-nav\">.*?</nav>\s*",
                         "", html, flags=re.S)
        html = new
        changed.append("네비 교체")
    else:
        changed.append("네비")

    # 문서 목차 스크립트와 스타일은 네비와 함께 매번 주입하므로 이전 판본을 지운다.
    html = html.replace('<link rel="stylesheet" href="../docs-nav.css">', '')
    html = html.replace('<script src="../docs-nav.js" defer></script>', '')

    # 로컬 미리보기 서버와 GitHub Pages 양쪽에서 한글을 안정적으로 해석한다.
    if not re.search(r'<meta\s+charset=["\']?utf-8', html, re.I):
        html = '<meta charset="utf-8">\n' + html

    m = re.search(r"(<title>.*?</title>\s*\n?)", html, re.S)
    if m:
        html = html[: m.end()] + nav_html(title) + html[m.end():]
    else:
        html = nav_html(title) + html

    html = extend(insert_vision_reel(html, path.stem), path.stem)

    # 매 실행마다 빈 줄이 한 줄씩 쌓여 49편 전체가 '수정됨'으로 잡히던 문제.
    # 자동 루틴이 매일 도는 이상 무의미한 커밋이 계속 생기므로 여기서 정규화한다.
    html = re.sub(r"\n{3,}", "\n\n", html)

    # 내용이 실제로 달라졌을 때만 쓴다 — 멱등성을 보장해야
    # git 이 '변경 없음'을 정확히 판단할 수 있다.
    if html == original:
        return "변경 없음"
    path.write_text(html, encoding="utf-8")
    return ", ".join(changed) or "변경 없음"


def main() -> None:
    if not DOCS_DIR.exists():
        print(f"docs 폴더가 없습니다: {DOCS_DIR}")
        return
    done, missing = 0, []
    # 행 뒤에 필드가 늘어도(태그 등) 깨지지 않게 앞쪽만 받는다
    for row in DOCS:
        title, sub, uid, slug, stage, summ, date = row[:7]
        p = DOCS_DIR / f"{slug}.html"
        if not p.exists():
            missing.append(slug)
            continue
        note = process(p, title)
        done += 1
        print(f"  {slug:26} {note}")
    print(f"\n  처리 {done}편" + (f" · 누락 {len(missing)}편: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
