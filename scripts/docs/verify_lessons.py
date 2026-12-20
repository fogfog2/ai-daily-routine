"""Validate generated lessons against the local catalog and reviewed sources."""
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from catalog import DOCS
from docs.gen_practice import LESSONS
from docs.experiments import lab_slugs

PAGES = HERE.parents[1] / "site-pages"
ID = re.compile(r"\b\d{4}\.\d{4,5}\b")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def verify(pages=PAGES):
    docs = pages / "docs"
    catalog = json.loads((pages / "data/artifacts.json").read_text())["items"]
    require([d[3] for d in DOCS] == [d["slug"] for d in catalog], "Stale catalog")
    labs = lab_slugs(pages)
    require(labs == {item["slug"] for item in catalog if item.get("hasLab")}, "Stale experiment index")
    sources = json.loads((HERE / "arxiv-titles.json").read_text())
    ids, backlinks, bodies = set(), set(), {}
    for item in catalog:
        slug = item["slug"]
        path = docs / (slug + ".html")
        raw = path.read_text()
        require(raw.count("<footer>") == 1 and "<section" in raw, slug + ": missing sections or sources")
        refs = raw.split("<footer>")[1].split("</footer>")[0]
        require("<li" in refs, slug + ": empty reading list")
        ids.update(ID.findall(refs))
        for url in re.findall(r'href="([^"]+)"', raw):
            target = urlsplit(html.unescape(url))
            if target.scheme or target.netloc or not target.path:
                continue
            link = (docs / unquote(target.path)).resolve()
            require(link.is_relative_to(pages.resolve()) and link.exists(), slug + ": missing " + url)
        bodies[slug] = raw
        for target in re.findall(r'href="([a-z0-9-]+)\.html(?:#[^"]*)?"', raw.split("<footer>")[0]):
            if slug != target:
                backlinks.add(target)
    for lesson in LESSONS:
        require(lesson.slug in backlinks, lesson.slug + ": no incoming links")
        require(html.escape(lesson.code) in bodies[lesson.slug], lesson.slug + ": stale example")
        require(len(lesson.refs.split()) >= 5, lesson.slug + ": missing references")
    unreviewed = sorted(ids - {key for key, title in sources.items() if title.strip()})
    if unreviewed:
        print("Review new arXiv titles against original publications:", ", ".join(unreviewed))
    require(bodies["dino-self-distillation"].count('<!-- dino-practice -->') == 1, "DINO extension missing or duplicated")
    # Compute each example from the stated inputs, independently of the generators.
    dense_bytes = 64 * 64 * 16 // 8
    sparse_bytes = 64 * 64 // 2 * (16 + 2) // 8
    scale, zero = 0.25, -3
    code = round(0.625 / scale) + zero
    roots = [p ** 0.25 for p in (.999, .0009, .0001)]
    softened = ", ".join(f"{v / sum(roots):.4f}" for v in roots)
    checks = {
        "knowledge-distillation": [
            softened, f"{9**.25:.3f}", f"{1-410/668:.2%}", f"{77/79.5:.2%}", 'reduction="batchmean"',
        ],
        "efficient-backbone": [
            f"{144*(24+9+24):,}개", f"{24*24*9:,}개", f"{56*56*144*2*2//1024:,} KiB",
        ],
        "peft-adapters": [f"{4*(56+112)/(56*112):.2%}", f"{56*(1+9)}개", f"{56*9}개"],
        "repvit": [f"{80.0-78.6:.1f}%p", "2307.09283", "replace_batchnorm(fused)"],
        "pruning-sparsity": [
            f"{dense_bytes:,}바이트", f"{sparse_bytes:,}바이트", f"{sparse_bytes/dense_bytes:.2%}",
            f"{1/(2*(2/3)):.2f}", "2301.12900",
        ],
        "qat": [
            f"q = −{abs(code)}", f"복원값은 {(code-zero)*scale}", f"{(127-zero)*scale}다",
            f"{7*scale}다", f"{69.41-69.13:.2f}%p", "QuantizeLinear",
        ],
        "test-time-adaptation": [f"{53.85-52.37:.2f}%p", "steps=1", "2603.26096"],
        "similarity-threshold": [f"{1_000_000 * .00608:,.0f} 건", f"{3102/6142:.2%}", f"{1-(1-.00608)**100:.2%}", "ByteTrack"],
        "yolov5": [f"{sum((n//s)**2 for s in (8,16,32))*k:,}" for n in (416,640) for k in (1,3)],
        "ondevice-quantization": [f"{round(.3/(.001*1e-7)):,}", "FP16"],
        "lora": [f"{8*(4096+4096):,}", f"{16/4096:.2%}", "56GB"],
        "evaluation-benchmarks": ["HOTA", "pass@k", f"${20/75:.3f}"],
    }
    for slug, fragments in checks.items():
        for fragment in fragments:
            require(fragment in bodies[slug], slug + ": recheck " + fragment)
    print(f"Lessons {len(catalog)} · labs {len(labs)} · referenced arXiv IDs {len(ids)} · pending {len(unreviewed)}")

if __name__ == "__main__":
    verify()
