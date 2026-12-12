"""Detect built-in sensor labs and the shared lesson widgets."""
import re

def lab_slugs(pages):
    js = (pages / "docs-nav.js").read_text(encoding="utf-8")
    slugs = set(re.findall(r"^    '([a-z0-9-]+)': \{\s*title:", js, re.M))
    slugs.update(re.findall(r"^  experiments\.([a-z0-9]+) = experiments\[", js, re.M))
    slugs.update(p.stem for p in (pages / "docs").glob("*.html")
                 if '<section id="experiment">' in p.read_text(encoding="utf-8"))
    return slugs
