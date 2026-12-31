"""Decode the finished episode, replay the measurements and check the local article."""

import json
import math
import mimetypes
import re
import subprocess
import sys
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urljoin
from urllib.request import urlopen
from zipfile import ZipFile

import av
import numpy as np
from film import END, HERE, OUT, ROOT, WORK, C, D
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

sys.path.insert(0, str(HERE.parent / "produce-lab"))
from check_site import Serve


def movie():
    mp4 = OUT / "overview.mp4"
    assert list(OUT.glob("*.mp4")) == [mp4]
    assert Image.open(OUT / "overview.preview.jpg").size == (1080, 1920)
    with av.open(str(mp4)) as f:
        a, v = f.streams.audio[0], f.streams.video[0]
        v.thread_type = "AUTO"
        assert (v.width, v.height, v.name, v.pix_fmt, v.average_rate) == (
            1080,
            1920,
            "h264",
            "yuv420p",
            24,
        )
        assert (a.name, a.rate, a.metadata["language"]) == ("aac", 48000, "kor")
        assert abs(float(v.duration * v.time_base - a.duration * a.time_base)) < 0.05
        n = 0
        for frame in f.decode(v):
            assert abs(frame.time - n / 24) < 0.001
            if n % 24 == 0 or n == v.frames - 1:
                assert frame.to_ndarray(format="gray").std() > 15
            n += 1
        assert n == math.ceil(END * 24) == v.frames
    l = subprocess.run(
        [
            get_ffmpeg_exe(),
            "-nostats",
            "-i",
            mp4,
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stderr.decode(errors="replace")
    loud = float(re.findall(r"I:\s*(-?[\d.]+) LUFS", l)[-1])
    assert -17 < loud < -15, loud
    cues = []

    def sec(stamp):
        h, m, s = stamp.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)

    for block in (OUT / "ko.vtt").read_text("utf8").strip().split("\n\n")[1:]:
        time, text = block.splitlines()
        start, end = map(sec, time.split(" --> "))
        assert 0 <= start < end <= END and (not cues or cues[-1][1] <= start)
        cues.append((start, end, text))
    transcript = (OUT / "script.txt").read_text("utf8")
    for q in C:
        parts = []
        for a, b, s in cues:
            if q["start"] - 0.001 <= a and b <= q["end"] + 0.001:
                if parts and s.startswith(parts[-1]):
                    parts.pop()
                parts.append(s)
        assert " ".join(parts) == q["text"] and q["text"] in transcript
    return {
        "frames": n,
        "duration": n / 24,
        "LUFS": loud,
        "captions": len(cues),
        "sentences": len(C),
    }


def files():
    for i in [1, 2, 3]:
        with Image.open(OUT / f"figure-{i}.png") as im:
            assert im.size == (3000, 1750)
            im.verify()
    pdf = PdfReader(OUT / "notes.pdf")
    assert len(pdf.pages) == 3 and "0.2076" in pdf.pages[2].extract_text()
    with ZipFile(OUT / "experiment.zip") as z, TemporaryDirectory() as tmp:
        assert z.testzip() is None
        for f in z.namelist():
            assert Path(f).name == f
            if f.endswith((".py", ".md", ".json")):
                assert not re.search(
                    rb"(?i)[ce]:[\\/]|/users/", z.read(f).replace(b"https:/", b"")
                )
        z.extractall(tmp)
        subprocess.run(
            [sys.executable, "experiment.py"], cwd=tmp, check=True, capture_output=True
        )
        assert json.loads((Path(tmp) / "results.json").read_text()) == D
        with (
            np.load(Path(tmp) / "measures.npz") as new,
            np.load(WORK / "measures.npz") as base,
        ):
            assert all(np.array_equal(new[k], base[k]) for k in base.files)
    return True


def browser(n):
    mimetypes.add_type("text/vtt", ".vtt")
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Serve, directory=str(ROOT / "ai-concepts"))
        ) as http,
        sync_playwright() as p,
    ):
        Thread(target=http.serve_forever, daemon=True).start()
        url = "http://127.0.0.1:" + str(http.server_port)
        chrome = p.chromium.launch(channel="chrome", headless=True)
        for w in (390, 1366):
            page = chrome.new_page(
                viewport={"width": w, "height": 890},
                color_scheme="dark" if w == 390 else "light",
            )
            errors = []
            page.on("pageerror", lambda exc, log=errors: log.append(str(exc)))
            page.set_default_timeout(11000)
            page.goto(url + "/videos.html", wait_until="domcontentloaded")
            page.fill("#video-search", "SPAR 답변")
            card = page.locator(".video-card:visible")
            assert card.count() == 1
            card.locator('[data-vote="like"]').click()
            card.locator("h2 a").click()
            panel = page.locator(".vr-candidate[open]")
            panel.wait_for()
            assert HERE.name in page.url
            btn = panel.locator('[data-vote="like"]')
            assert btn.get_attribute("aria-pressed") == "true"
            btn.click()
            v = panel.locator("video")
            v.evaluate(
                "async v=>{v.muted=true;v.textTracks[0].mode='hidden';await v.play();v.currentTime=63.4}"
            )
            page.wait_for_function(
                "()=>{let v=document.querySelector('video');return !v.seeking && v.currentTime>=63.4 && v.textTracks[0].activeCues?.length>0}"
            )
            assert v.evaluate("v=>{v.pause();return v.textTracks[0].cues.length}") == n
            root = page.locator("#trial")
            for i, r in enumerate(D["cases"]):
                root.locator(f'[data-case="{i}"]').click()
                assert root.locator(
                    "strong"
                ).inner_text() == f"고립도 {r['I']:.2f} · " + (
                    "정답" if r["correct"] else "오답"
                )
            vals = root.evaluate("""lab=>{
              const selects=lab.querySelectorAll('select'),data=[];
              for(let i=0;i<256;i++){
                selects.forEach((el,j)=>el.selectedIndex=(i>>(6-j*2))&3);
                selects[0].dispatchEvent(new Event("change"));
                data.push(lab.querySelector("strong").innerText)
              }
              return data;
            }""")
            for s, (d, a, iso, ok) in zip(
                vals, np.load(WORK / "measures.npz")["all_scores"], strict=True
            ):
                assert s == f"고립도 {iso:.2f} · " + ("정답" if ok else "오답")
            root.locator('[data-case="3"]').click()
            root.screenshot(path=WORK / f"web{w}.png")
            assert page.evaluate("document.documentElement.scrollWidth") <= w
            links = page.locator("#downloads a,figure a[download]").all()
            assert len(links) == 8
            for link in links:
                href = urljoin(page.url, link.get_attribute("href"))
                with urlopen(href, timeout=20) as remote:
                    assert remote.read() == (OUT / href.split("/")[-1]).read_bytes()
            assert not errors, errors
            print(w, "passed", flush=True)
            page.close()
        chrome.close()
        http.shutdown()
    return True


if __name__ == "__main__":
    report = movie()
    print(report, flush=True)
    report["reproduction"] = files()
    report["browser"] = browser(report["captions"])
    (WORK / "qa.json").write_text(json.dumps(report, indent=2), encoding="utf8")
