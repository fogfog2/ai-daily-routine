"""Check gallery, local seeking, caption timing and every condition in a temporary browser profile."""

import hashlib
import json
import mimetypes
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urljoin
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
TOPICS = json.loads((HERE / "topics.json").read_text("utf8"))


class Serve(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_head(self):
        self.remaining = None
        if self.path.split("?")[0].endswith(".mp4") and self.headers.get("Range"):
            from pathlib import Path

            file = Path(self.translate_path(self.path))
            if not file.exists():
                return super().send_head()
            length = file.stat().st_size
            start, end = self.headers["Range"].split("=")[1].split("-")
            start, end = int(start), min(int(end or length - 1), length - 1)
            self.remaining = end - start + 1
            self.send_response(206)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(self.remaining))
            self.send_header("Content-Range", f"bytes {start}-{end}/{length}")
            self.end_headers()
            handle = file.open("rb")
            handle.seek(start)
            return handle
        return super().send_head()

    def copyfile(self, src, dest):
        try:
            if self.remaining is None:
                return super().copyfile(src, dest)
            while self.remaining > 0:
                chunk = src.read(min(self.remaining, 65536))
                if not chunk:
                    break
                dest.write(chunk)
                self.remaining -= len(chunk)
        except (ConnectionError, BrokenPipeError):
            pass


def check():
    mimetypes.add_type("text/vtt", ".vtt")
    pages = ROOT / "ai-concepts"
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Serve, directory=str(pages))
        ) as server,
        sync_playwright() as p,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        url = "http://127.0.0.1:" + str(server.server_port)
        browser = p.chromium.launch(channel="chrome", headless=True)
        for width in (390, 1366):
            page = browser.new_page(
                viewport={"width": width, "height": 900},
                color_scheme="dark" if width == 390 else "light",
            )
            page.set_default_timeout(12000)
            errors = []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            for key, topic in TOPICS.items():
                work = ROOT / "video-runtime/produce-lab" / key
                out = pages / "media/vision" / topic["slug"]
                page.goto(
                    url + "/videos.html?series=71-75", wait_until="domcontentloaded"
                )
                assert page.locator(".video-card:visible").count() == 5
                page.fill("#video-search", topic["topic"])
                card = page.locator(".video-card:visible")
                assert card.count() == 1
                card.locator('[data-vote="like"]').click()
                card.locator("h2 a").click()
                panel = page.locator(".vr-candidate[open]")
                panel.wait_for()
                assert topic["slug"] in page.url
                like = panel.locator('[data-vote="like"]')
                assert like.get_attribute("aria-pressed") == "true"
                like.click()
                root = page.locator("#fruit-test")
                assert root.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
                rows = json.loads((HERE / f"probe-{key}.json").read_text("utf8"))
                for j, row in enumerate(rows):
                    root.locator("button").nth(j).click()
                    assert root.locator("strong").inner_text() == row["value"]
                    assert root.locator(".point").text_content() == row["point"]
                    assert (
                        root.locator("img:visible")
                        .get_attribute("src")
                        .endswith(row["file"])
                    )
                root.screenshot(path=work / f"web{width}.png")
                video = panel.locator("video")
                video.evaluate(
                    """async v=>{v.muted=true;v.textTracks[0].mode='hidden';await v.play();v.currentTime=51}"""
                )
                page.wait_for_function("""()=>{const v=document.querySelector('.vr-candidate video');
                  return v.currentTime>51.1 && v.textTracks[0].activeCues.length>0}""")
                result = video.evaluate(
                    """v=>{v.pause();return [v.videoWidth,v.videoHeight,v.textTracks[0].cues.length]}"""
                )
                assert result == [
                    1080,
                    1920,
                    len(json.loads((work / "timeline.json").read_text("utf8"))),
                ]
                files = page.locator("#downloads a,figure a[download]").all()
                assert len(files) == 8
                if width == 390:
                    for a in files:
                        path = urljoin(page.url, a.get_attribute("href"))
                        with urlopen(path, timeout=30) as remote:
                            assert (
                                hashlib.sha256(remote.read()).digest()
                                == hashlib.sha256(
                                    (out / path.split("/")[-1]).read_bytes()
                                ).digest()
                            )
                assert not errors, errors
                print(key, width, result, len(rows), "states checked", flush=True)
            for folder in [
                d["file"]
                for d in json.loads(
                    (HERE.parents[1] / "candidates/catalog.json").read_text("utf8")
                )
                if 58 <= d.get("episode", 0) <= 70
                or d["file"].startswith(("quality-metrics/", "wsp-lab/"))
            ] + ["flashattention-online/video.mp4"]:
                page.goto(url + "/videos.html", wait_until="domcontentloaded")
                card = page.locator(f'.video-card:has([data-video-id="{folder}"])')
                card.locator("h2 a").click()
                video = page.locator(
                    f'.vision-reel[open]:has([data-video-id="{folder}"]) video'
                )
                video.wait_for()
                video.evaluate(
                    """async v=>{v.muted=true;v.textTracks[0].mode='hidden';await v.play();v.currentTime=v.duration/2}"""
                )
                page.wait_for_function(
                    """()=>{const v=document.querySelector('.vision-reel[open] video');return !v.seeking && v.currentTime>30 && v.textTracks[0].cues?.length>0}"""
                )
                count = video.evaluate("v=>v.textTracks[0].cues.length")
                assert count == (pages / "media/vision" / folder).with_name(
                    "ko.vtt"
                ).read_text("utf8").count("-->")
                print(folder, width, count, flush=True)
            assert not errors, errors
            page.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    check()
