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
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from zipfile import ZipFile

import av
from film import END, HERE, OUT, WORK, C, D
from graphics import MEAS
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
    pdf = PdfReader(OUT / "wsp-lab.pdf")
    assert len(pdf.pages) == 3 and "가격표" in pdf.pages[0].extract_text()
    assert MEAS == json.loads((HERE / "measurements.json").read_text("utf8"))
    with ZipFile(OUT / "experiment.zip") as z, TemporaryDirectory() as temp:
        assert z.testzip() is None
        assert all(
            not Path(x).is_absolute() and ".." not in Path(x).parts
            for x in z.namelist()
        )
        z.extractall(temp)
        subprocess.run(
            [sys.executable, "experiment.py", "replay"],
            cwd=temp,
            check=True,
            capture_output=True,
        )
        for key, values in [("values", D), ("measurements", MEAS)]:
            for folder in [".", "replay"]:
                assert (
                    json.loads(
                        (Path(temp) / folder / (key + ".json")).read_text("utf8")
                    )
                    == values
                )
    print("verified figures, PDF and fresh replay of 24 inputs", flush=True)


def interact(page, w, where):
    root = page.locator("#probe")
    root.locator("button").first.wait_for()
    for row in MEAS:
        results = root.evaluate(
            """(el,row)=>{
          const s=el.shadowRoot;
          const set=(key,v)=>s.querySelector('[data-key="'+key+'"][data-value="'+v+'"]').click();
          set('layout',row.layout);set('truth',row.truth);set('overlap',Number(row.overlap));set('color',row.color)
          return [s.querySelector('.tray').dataset.sample,...[...s.querySelectorAll('.card b')].map(t=>t.textContent)]
        }""",
            row,
        )
        assert results[0] == row["id"]
        for v, ans in zip(D.values(), results[1:], strict=True):
            d = next(x for x in v["rows"] if x["id"] == row["id"])
            assert ans == str(d["answer"]) + "알 · " + (
                "정답" if d["correct"] else "오답"
            )
    for mode in (1, 0):
        root.locator(f'[data-key="mask"][data-value="{mode}"]').click()
        assert root.locator(".tray").evaluate("""async el=>{
          const im=new Image();im.src=el.style.backgroundImage.split('"')[1];await im.decode();
          return im.naturalWidth===1792 && im.naturalHeight===2304
        }""")
    assert root.evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    root.screenshot(path=WORK / f"{where}{w}.png")
    assert page.evaluate("document.documentElement.scrollWidth") <= w
    assert "금속판" not in page.locator("body").inner_text()


def play(page, v, n):
    assert v.get_attribute("src").split("?")[0].endswith("wsp-lab/overview.mp4")
    v.evaluate(
        "async v=>{v.muted=true;v.textTracks[0].mode='hidden';await v.play();v.currentTime=63.6}"
    )
    page.wait_for_function(
        "()=>{let v=document.querySelector('video');return !v.seeking && v.currentTime>=63.6 && v.textTracks[0].activeCues?.length>0}"
    )
    assert v.evaluate("v=>{v.pause();return v.textTracks[0].cues.length}") == n
    assert abs(v.evaluate("v=>v.duration") - END) < 0.1


def browser(n, base=None):
    mimetypes.add_type("text/vtt", ".vtt")
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Serve, directory=str(OUT.parents[2]))
        ) as server,
        sync_playwright() as p,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        url = (
            base.rstrip("/") if base else "http://127.0.0.1:" + str(server.server_port)
        )
        chrome = p.chromium.launch(channel="chrome", headless=True)
        for w in (390, 1366):
            page = chrome.new_page(
                viewport={"width": w, "height": 890},
                color_scheme="dark" if w == 390 else "light",
            )
            errors = []
            page.on("pageerror", lambda exc, log=errors: log.append(str(exc)))
            page.set_default_timeout(26000 if base else 11000)
            page.goto(
                url + "/videos.html?v=20270101-tomato", wait_until="domcontentloaded"
            )
            page.fill("#video-search", "WSP 검증 실험")
            card = page.locator(".video-card:visible")
            assert card.count() == 1 and "방울토마토" in card.inner_text()
            assert (
                card.locator("[data-video-id]").get_attribute("data-video-id")
                == "wsp-lab/overview.mp4"
            )
            if not base:
                card.locator('[data-vote="like"]').click()
            card.locator("h2 a").click()
            panel = page.locator(".vr-candidate[open]")
            panel.wait_for()
            assert "wsp-lab.html#candidate-" in page.url
            if not base:
                btn = panel.locator('[data-vote="like"]')
                assert btn.get_attribute("aria-pressed") == "true"
                btn.click()
            play(page, panel.locator("video"), n)
            interact(page, w, "article")
            links = page.locator('#downloads a[href*="media/vision"]').all()
            assert len(links) == 4
            if w == 390:
                for link in links:
                    href = urljoin(page.url, link.get_attribute("href"))
                    path = OUT / Path(urlsplit(href).path).name
                    with urlopen(href, timeout=60) as remote:
                        data = remote.read()
                        if path.suffix == ".vtt":
                            assert (
                                data.decode().splitlines()
                                == path.read_text("utf8").splitlines()
                            )
                        else:
                            assert data == path.read_bytes()
            page.goto(
                url + "/wsp.html?v=20270101-tomato", wait_until="domcontentloaded"
            )
            page.locator("#play" if w == 390 else "#watch").click()
            play(page, page.locator("#movie video"), n)
            page.keyboard.press("Escape")
            interact(page, w, "hub")
            assert not errors, errors
            print(
                w,
                "gallery, article, player, captions, downloads, hub, 24 x 4 results OK",
                flush=True,
            )
            page.close()
        chrome.close()
        server.shutdown()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        browser((OUT / "ko.vtt").read_text("utf8").count(" --> "), sys.argv[1])
    else:
        report = movie()
        print(report, flush=True)
        files()
        browser(report["captions"])
