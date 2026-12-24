"""Refresh arXiv keyword sets transactionally or build the offline WSP page data."""

import argparse
import json
import re
import time
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "wsp"
SOURCE = STORE / "snapshot.json"
PAGES = ROOT / "site-pages"
if not PAGES.is_dir():
    PAGES = ROOT.parent / "ai-concepts"
START = date(2026, 11, 2)
TERMS = [
    "weight-space programming",
    "model editing",
    "model merging",
    "weight space learning",
    "low-rank adaptation",
    "machine unlearning",
]
ID = re.compile(r"\d{4}\.\d{5}")


def query(term, end, cursor):
    search = f'(ti:"{term}" OR abs:"{term}") AND submittedDate:[{START:%Y%m%d}0000 TO {end:%Y%m%d}2359]'
    params = {"search_query": search, "max_results": 500}
    if cursor:
        params["start"] = cursor
    url = "https://export.arxiv.org/api/query?" + urlencode(params)
    req = Request(
        url,
        headers={
            "User-Agent": "AIConceptsWSP/1.0 (https://github.com/fogfog2/ai-concepts)"
        },
    )
    with urlopen(req, timeout=60) as response:
        feed = ElementTree.fromstring(response.read())
    if int(feed.findtext("{*}startIndex")) != cursor:
        raise ValueError("Unexpected result offset")
    return int(feed.findtext("{*}totalResults")), feed.findall("{*}entry")


def refresh(end):
    records = {}
    for term in TERMS:
        found = set()
        total = None
        while total is None or len(found) < total:
            if records:
                time.sleep(3.2)
            count, entries = query(term, end, len(found))
            if not entries or (total is not None and count != total):
                raise ValueError(f"Incomplete results for {term}")
            total = count
            for e in entries:
                key = e.findtext("{*}id").split("/")[-1].split("v")[0]
                row = {
                    "id": key,
                    "date": e.findtext("{*}published")[:10],
                    "title": " ".join(e.findtext("{*}title").split()),
                }
                existing = records.setdefault(key, dict(**row, terms=[]))
                if key in found or any(existing[k] != v for k, v in row.items()):
                    raise ValueError(f"Inconsistent arXiv record {key}")
                existing["terms"].append(term)
                found.add(key)
        if len(found) != total:
            raise ValueError(f"Incomplete results for {term}")
        print(term, total, flush=True)
    return {
        "start": str(START),
        "asOf": str(end),
        "terms": TERMS,
        "papers": sorted(
            records.values(), key=lambda p: (p["date"], p["id"]), reverse=True
        ),
    }


def validate(data, notes):
    end = date.fromisoformat(data["asOf"])
    if data["start"] != str(START) or data["terms"] != TERMS:
        raise ValueError("Different query window or keywords")
    ids = set()
    for row in data["papers"]:
        key = row["id"]
        if (
            not ID.fullmatch(key)
            or key in ids
            or not row["title"].strip()
            or not START <= date.fromisoformat(row["date"]) <= end
            or not row["terms"]
            or len(set(row["terms"])) != len(row["terms"])
            or not set(row["terms"]) <= set(TERMS)
        ):
            raise ValueError(row)
        ids.add(key)
    if {t for row in data["papers"] for t in row["terms"]} != set(TERMS):
        raise ValueError("Empty series")
    seen = set()
    for note in notes:
        if (
            note["id"] not in ids
            or note["id"] in seen
            or not all(
                note[k].strip() for k in ("label", "headline", "summary", "prompt")
            )
        ):
            raise ValueError(note)
        seen.add(note["id"])


def save(path, text):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(text + "\n", encoding="utf-8")
    temp.replace(path)


def validate_fields(fields):
    required = ("model", "goal", "keep", "baseline", "test")
    if not fields or "alternate" not in fields[0]:
        raise ValueError("The first WSP field needs a second LLM example")
    for field in fields:
        if not re.fullmatch(
            r"docs/[a-z0-9-]+\.html|https://arxiv\.org/abs/\d{4}\.\d{4,5}", field["url"]
        ):
            raise ValueError(field["url"])
        if not all(
            field[k].strip()
            for k in ("name", "en", "intro", "icon", "detail", "check", *required)
        ):
            raise ValueError(field)
        if "alternate" in field and not all(
            field["alternate"][k].strip() for k in required
        ):
            raise ValueError(field["alternate"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--pages", type=Path, default=PAGES)
    args = parser.parse_args()
    data = (
        refresh(datetime.now(UTC).date())
        if args.refresh
        else json.loads(SOURCE.read_text("utf8"))
    )
    notes = json.loads((STORE / "briefings.json").read_text("utf8"))
    fields = json.loads((STORE / "fields.json").read_text("utf8"))
    validate_fields(fields)
    validate(data, notes)
    if args.refresh:
        save(SOURCE, json.dumps(data, ensure_ascii=False, indent=2))
    # A local script also works when opening wsp.html directly from disk.
    payload = json.dumps(
        dict(**data, notes=notes, fields=fields),
        ensure_ascii=False,
        separators=(",", ":"),
    )
    save(
        args.pages / "data/wsp.js",
        "// Generated by scripts/build-wsp.py\nwindow.WSP_DATA = " + payload + ";",
    )
    print(data["asOf"], len(data["papers"]), "unique papers")


if __name__ == "__main__":
    main()
