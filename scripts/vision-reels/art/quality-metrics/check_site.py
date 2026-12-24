"""Check gallery, local seeking, caption timing and every pair in a temporary browser profile."""

from graphics import WORK, ROOT, OUT, R
from playwright.sync_api import sync_playwright
from threading import Thread
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import mimetypes, sys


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


def test(offline):
    mimetypes.add_type("text/vtt", ".vtt")
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Serve, directory=str(ROOT / "ai-concepts"))
        ) as server,
        sync_playwright() as api,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        public = "--public" in sys.argv
        url = (
            "https://fogfog2.github.io/ai-concepts"
            if public
            else "http://127.0.0.1:" + str(server.server_port)
        )
        b = api.chromium.launch(
            channel="chrome",
            headless=True,
            args=[
                "--disable-gpu",
                "--disable-component-update",
                "--renderer-process-limit=2",
            ],
        )
        for width, height in [(390, 844), (1366, 900)]:
            page = b.new_page(viewport=dict(width=width, height=height))
            page.set_default_timeout(45000 if public else 10000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(url + "/videos.html", wait_until="domcontentloaded")
            page.fill("#video-search", "화질 평가 지표")
            card = page.locator("article:visible").filter(has_text="PSNR은 같은데")
            assert card.count() == 1
            card.locator("[data-vote=like]").click()
            card.locator("h2 a").click()
            page.wait_for_selector(".vr-candidate[open]")
            assert (
                page.locator(".vr-candidate[open] [data-vote=like]").get_attribute(
                    "aria-pressed"
                )
                == "true"
            )
            page.locator(".vr-candidate[open] [data-vote=like]").click()
            assert page.locator('[data-video-id="pr-iqa/video.mp4"]').count() == 1
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth + 1"
            )
            for d in ["5", "10", "20", "shift"]:
                page.locator('[data-d="' + d + '"]').click()
                for mode in ["ssim", ""]:
                    page.locator('[data-map="' + mode + '"]').click()
                    page.evaluate("() => Promise.all([iqL.decode(),iqR.decode()])")
                    assert page.locator("#iqR").evaluate("e=>e.naturalWidth") == (
                        470 if mode else 480
                    )
                    key = "shift" if d == "shift" else "B" + d
                    assert (
                        f"{R[key]['ssim']:.3f}" in page.locator("#iqTable").inner_text()
                    )
                    if d == "10" and mode:
                        page.locator(".bench").screenshot(path=WORK / f"web{width}.png")
            page.locator("#iqSlider").press("Home")
            assert "100%" in page.locator("#iqL").evaluate("i=>i.style.clipPath")
            if not offline:
                page.locator(".vr-candidate video").evaluate("""async v=>{
                 v.muted=true;v.textTracks[0].mode='hidden';await v.play();v.currentTime=100;
                }""")
                page.wait_for_function(
                    """()=>{let v=document.querySelector('.vr-candidate video');return v.currentTime>100.1 && v.textTracks[0].activeCues.length>0}"""
                )
                result = page.locator(".vr-candidate video").evaluate(
                    "v=>{v.pause();return [v.duration,v.videoWidth,v.videoHeight,v.textTracks[0].cues.length]}"
                )
                assert result[1:] == [1080, 1920, 44], result
            for link in page.locator(".iqa .files a").all():
                if width != 390 or "--skip-downloads" in sys.argv:
                    continue
                path = link.get_attribute("href")
                if offline and path.endswith(".mp4"):
                    continue
                from urllib.request import urlopen
                from urllib.parse import urljoin
                import hashlib

                with (
                    urlopen(urljoin(url + "/docs/", path), timeout=60) as download,
                    (OUT / path.split("/")[-1]).open("rb") as expected,
                ):
                    if path.endswith((".vtt", ".txt")):
                        # Git may check text out as CRLF on Windows and serve it as LF.
                        assert download.read().replace(
                            b"\r\n", b"\n"
                        ) == expected.read().replace(b"\r\n", b"\n"), path
                        continue
                    assert (
                        hashlib.file_digest(download, "sha256").digest()
                        == hashlib.file_digest(expected, "sha256").digest()
                    ), path
            assert not errors, errors
            print("passed", width)
            page.close()
        b.close()
        server.shutdown()


if __name__ == "__main__":
    test("layout" in sys.argv)
