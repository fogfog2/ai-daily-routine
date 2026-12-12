"""Print the reading note and bundle the exact synthetic experiment for download."""

import json
from zipfile import ZIP_DEFLATED, ZipFile

from base import DATA, HERE, METHODS, OUT, WORK
from playwright.sync_api import sync_playwright


def note():
    html = (
        (HERE / "note.html")
        .read_text("utf-8")
        .replace('src="figure-', f'src="{OUT.as_uri()}/figure-')
    )
    src = WORK / "note.html"
    src.write_text(html, encoding="utf-8")
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.goto(src.as_uri())
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        assert page.evaluate("[...document.images].every(i=>i.naturalWidth===3000)")
        gaps = page.evaluate(
            "[...document.querySelectorAll('footer')].map(el=>el.getBoundingClientRect().top-el.previousElementSibling.getBoundingClientRect().bottom)"
        )
        print("Footer clearance in CSS pixels", gaps)
        assert min(gaps) > 0
        page.pdf(
            path=OUT / "pinn-heat.pdf",
            prefer_css_page_size=True,
            print_background=True,
        )
        browser.close()


def sample():
    data = {
        str(a): [
            [DATA[f"net_{a}_{k}.{name}"].tolist() for name in ("weight", "bias")]
            for k in (0, 2, 4)
        ]
        for a in METHODS
    }
    (HERE / "networks.json").write_text(
        json.dumps(data, separators=(",", ":")) + "\n", "utf8", newline="\n"
    )


def bundle():
    with ZipFile(OUT / "experiment.zip", "w", compression=ZIP_DEFLATED) as z:
        for filename in [
            "data.npz",
            "scores.csv",
            "observations.csv",
            "summary.json",
        ]:
            z.write(WORK / filename, filename)
        z.write(HERE / "experiment.py", "experiment.py")
        z.write(HERE / "experiment.md", "README.md")


if __name__ == "__main__":
    note()
    bundle()
    sample()
