"""Check gallery, local seeking, caption timing and every pair in a temporary browser profile."""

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
        if self.path.endswith(".mp4") and self.headers.get("Range"):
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
                work = ROOT / "video-runtime/thermal-lab" / key
                out = pages / "media/vision" / topic["folder"]
                page.goto(
                    url + "/videos.html?series=68-70", wait_until="domcontentloaded"
                )
                assert page.locator(".video-card:visible").count() == 3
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
                assert page.locator(".thermal").evaluate(
                    "e=>e.scrollWidth<=e.clientWidth+1"
                )
                slider = page.locator("#th-range")
                expected = json.loads((HERE / f"probe-{key}.json").read_text("utf8"))
                slider.press("Home")
                assert slider.input_value() == "0"
                rows = page.evaluate("""()=>{const e=document.querySelector('#th-range'),result=[];
                  for(let i=0;i<=Number(e.max);i++){
                    e.value=i;e.dispatchEvent(new Event('input'));
                    const maps=Array.from(document.querySelectorAll('.thermal canvas'),c=>{
                      const ctx=c.getContext('2d');
                      return Array.from({length:81},(_,k)=>Array.from(ctx.getImageData(50*(k%9)+22,50*Math.floor(k/9)+22,1,1).data).slice(0,3))});
                    result.push([maps,document.querySelector('.th-result').textContent]);
                  }return result;}""")
                assert len(rows) == expected["max"] + 1
                for i, (maps, readout) in enumerate(rows):
                    for side, colors in zip(["left", "right"], maps):
                        values = expected[side][
                            0 if side == "left" and key == "68" else i
                        ]
                        assert colors == [
                            expected["colors"][min(255, max(0, round(v * 255)))]
                            for v in values
                        ]
                    if key == "70":
                        if i == 64:
                            assert "1.95" in readout and "6.38" in readout
                    else:
                        assert f"{expected['scores'][i]:.2f}" in readout
                page.locator(".th-stage").screenshot(path=work / f"web{width}.png")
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
                files = page.locator(".th-files a").all()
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
            page.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    check()
