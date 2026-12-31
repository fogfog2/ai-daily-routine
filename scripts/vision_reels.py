"""Insert the optional video supplement in published vision articles."""

import json
import re
import subprocess
from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote

STUDIO = Path(__file__).parent / "vision-reels"
EPISODES = {
    "detr-lineage": [
        (
            "rt-detr-v4",
            "RT-DETRv4",
            "같은 입력이 학습과 추론에서 지나는 경로를 비교하세요.",
            [
                ("학습", "교사 DINOv3의 가중치를 고정하고, 같은 위치의 학생 특징이 교사 특징과 정렬되도록 학습합니다."),
                ("추론", "학습한 학생 검출기가 입력 영상에서 상자와 클래스를 예측합니다. 교사와 특징 정렬 가지는 학습 단계에서만 사용합니다."),
            ],
        )
    ],
    "depth-estimation": [
        (
            "endoda3",
            "EndoDA3",
            "같은 프레임에서 두 지도를 비교하세요.",
            [
                (
                    "깊이 잔차",
                    "예상 위치와 도구 끝이 어긋난 영역에 큰 깊이 잔차가 나타납니다.",
                ),
                (
                    "예측 신뢰도",
                    "같은 위치에서 어둡게 표시한 낮은 신뢰도는 이 잔차의 학습 기여를 줄입니다.",
                ),
            ],
        ),
        (
            "endostreamdepth",
            "EndoStreamDepth",
            "같은 위치의 합성 깊이 궤적을 비교하세요.",
            [
                (
                    "단일 프레임",
                    "같은 주름을 따라가며 얻은 프레임별 깊이의 흔들림을 보여주는 합성 예시입니다.",
                ),
                (
                    "시간 상태 추가",
                    "같은 관측 위에 시간 상태를 활용한 예시 궤적을 겹쳤습니다. 두 곡선 모두 작동 원리를 설명하기 위해 "
                    "만든 값입니다.",
                ),
            ],
        ),
    ],
    "rf-detr": [
        (
            "rf-detr-atto",
            "RF-DETR Atto",
            "타이머의 양 끝을 바꿔 보세요.",
            [
                (
                    "엔진 실행",
                    "T4의 엔진 실행 중앙값은 1.0ms입니다. TensorRT 10.4, FP16, 배치 1 조건입니다.",
                ),
                (
                    "전체 처리",
                    "입력 준비와 최종 검출 선택까지 포함합니다. 개발사는 전체 구간의 지연을 보고하지 않았습니다.",
                ),
            ],
        )
    ],
    "super-resolution": [
        (
            "mobile-int8-sr",
            "모바일 INT8 초해상도",
            "같은 두 계수의 반올림 순서를 바꿔 보세요.",
            [
                (
                    "각각 반올림",
                    "0.49를 각각 반올림하면 0 + 0 = 0입니다. 예시 무늬의 대비가 사라집니다.",
                ),
                (
                    "합산 후 반올림",
                    "0.49 + 0.49 = 0.98을 한 번 반올림하면 1입니다. 같은 무늬의 대비가 살아납니다.",
                ),
            ],
        )
    ],
    "local-features": [
        (
            "loma",
            "LoMa",
            "같은 네 대응의 허용 오차를 바꿔 보세요.",
            [
                ("2 px", "예시 오차 1·3·6·9px 중 1개가 들어와 PCK는 25%입니다."),
                (
                    "7 px",
                    "같은 네 대응 중 3개가 들어와 PCK는 75%입니다. 두 화면 모두 설명용 수치입니다.",
                ),
            ],
        )
    ],
}
# New episodes keep their article and comparison copy with their narration.
for episode_id in (
    "flow-correlation", "gyrodvd", "mobile-raw-denoising", "car-sam", "fastgamer",
    "spectral-mobile-color", "verifier-point-tracking", "nuwa-vit", "seele-3dgs", "pr-iqa",
    "yolox-simota", "soft-nms", "vit-patch-tokens", "clip-zero-shot", "controlnet-zero-conv",
    "bilalora-dehazing", "budget-vision-nas", "gradient-bit-allocation", "moeclip-patches", "stereo-training-data",
    "giou-enclosure", "mobilenetv4-uib", "dinov3-gram", "flashattention-online", "hawk-visual-tokens",
    "gradcam-class-map", "resnet-skip",
):
    spec = json.loads((STUDIO / f"{episode_id}.json").read_text(encoding="utf-8"))
    comparison = spec["comparison"]
    EPISODES.setdefault(spec["document"], []).append(
        (episode_id, spec["label"], comparison["prompt"], comparison["options"])
    )

START = "<!-- vision-reel:start -->"
END = "<!-- vision-reel:end -->"
ORIGINAL_METHOD = "Remotion으로 대본의 도식과 애니메이션을 그리고 한국어 해설과 자막을 붙였습니다."
CANDIDATES = defaultdict(list)
registered = {f"{entry[0]}/video.mp4" for entries in EPISODES.values() for entry in entries}


def catalog_entries():
    """Publish full lessons and retain only the separate historical production archive."""
    folder = STUDIO / "candidates"
    for item in json.loads((folder / "catalog.json").read_text("utf-8")):
        if item.get("kind") != "lesson" or item["file"].startswith("planned-candidates/"):
            raise ValueError(f"Only full lessons can be published: {item['file']}")
        if not (item.get("transcript") and item.get("preview") and item.get("duration")):
            raise ValueError(f"Missing lesson transcript, poster or duration: {item['file']}")
        yield item
    for item in json.loads((folder / "archived-labs.json").read_text("utf-8")):
        if "kind" in item or item["file"].startswith("planned-candidates/"):
            raise ValueError(f"Unexpected archived video: {item['file']}")
        yield {**item, "kind": "lab"}


for item in catalog_entries():
    path = item["file"]
    if (not re.fullmatch(r"[A-Za-z0-9_./-]+\.mp4", path) or
            any(part in ("", ".", "..") for part in path.split("/")) or path in registered):
        raise ValueError(f"Invalid or repeated video path: {path}")
    if not all(item[key].strip() for key in ("title", "topic", "method", "document")):
        raise ValueError(f"Missing video description: {path}")
    registered.add(path)
    CANDIDATES[item["document"]].append(item)
VIDEO_DOCUMENTS = set(EPISODES) | set(CANDIDATES)
LESSON_SERIES = {item["episode"]: item for items in CANDIDATES.values() for item in items
                 if item["kind"] == "lesson" and item.get("episode") in range(34, 56)}


SENSOR_SERIES = {item["episode"]: item for items in CANDIDATES.values() for item in items
                 if item["kind"] == "lesson" and item.get("episode") in range(58, 68)}


PRODUCE_SERIES = {item["episode"]: item for items in CANDIDATES.values() for item in items
                  if item["kind"] == "lesson" and item.get("episode") in range(71, 76)}

THERMAL_SERIES = {item["episode"]: item for items in CANDIDATES.values() for item in items
                  if item["kind"] == "lesson" and item.get("episode") in range(68, 71)}


def validate_media(pages):
    """Check both local media and tracked MP4s omitted by a sparse checkout."""
    media = pages / "media/vision"
    prefix = "media/vision/"
    tracked = subprocess.check_output(
        ["git", "-C", str(pages), "ls-files", "-z", "-v", "--", "media/vision"], encoding="utf-8"
    )
    present = {p.relative_to(media).as_posix() for p in media.rglob("*.mp4")}
    for line in tracked.split("\0"):
        if line[:2].upper() == "S " and line[2:].startswith(prefix) and line.endswith(".mp4"):
            present.add(line[2 + len(prefix):])
    if present != registered:
        raise ValueError(f"Unlisted MP4s: {sorted(present - registered)}; missing MP4s: {sorted(registered - present)}")
    missing_docs = sorted(slug for slug in VIDEO_DOCUMENTS if not (pages / "docs" / f"{slug}.html").is_file())
    if missing_docs:
        raise ValueError(f"Missing video articles: {missing_docs}")


def vote_controls(path):
    return f'''<div class="vr-votes" role="group" aria-label="내 영상 평가" data-video-id="{escape(path)}">
      <button type="button" data-vote="like" aria-pressed="false">좋아요</button>
      <button type="button" data-vote="dislike" aria-pressed="false">싫어요</button>
      <span role="status"></span></div>'''


def candidate_anchor(item):
    return "candidate-" + sha256(item["file"].encode()).hexdigest()[:16]


def preview(item):
    return item["file"][:-4] + ".preview.jpg" if item.get("preview") else ""


def preview_url(item):
    path = preview(item)
    if path and item.get("document") == "wsp-lab" and item.get("revision"):
        return path + "?v=" + quote(item["revision"], safe="")
    return path


def candidate_panel(item):
    title = escape(item["topic"] + " · " + item["title"])
    path = item["file"]
    revision = "?v=" + quote(item["revision"], safe="") if item.get("revision") else ""
    poster = f' data-poster="../media/vision/{escape(preview_url(item))}"' if preview(item) else ""
    label = {"lesson": "개념 해설", "lab": "제작 실험"}[item["kind"]]
    if item.get("duration"):
        label += " · " + item["duration"]
    track = ""
    links = '<a href="../videos.html">영상 보관함</a>'
    if item.get("transcript"):
        folder = "../media/vision/" + escape(path.rsplit("/", 1)[0])
        track = f'<track kind="captions" src="{folder}/ko.vtt{revision}" srclang="ko" label="한국어">'
        links += f'<a href="{folder}/script.txt{revision}">시간표와 전체 대본</a>'
    number = item.get("episode")
    if number:
        label = f"{number}편 본편 · {item['duration']}"
    if number in LESSON_SERIES:
        links += '<a href="../videos.html?series=34-55">34–55편 모아보기</a>'
    if number in SENSOR_SERIES:
        links += '<a href="../videos.html?series=58-67">58–67편 모아보기</a>'
        links += '<a href="#experiment">웹 실험</a><a href="#downloads">실험 자료</a>'
    if number in PRODUCE_SERIES:
        links += '<a href="../videos.html?series=71-75">71–75편 모아보기</a>'
        links += '<a href="#experiment">웹 실험</a><a href="#downloads">실험 자료</a>'
    if number in THERMAL_SERIES:
        links += '<a href="../videos.html?series=68-70">68–70편 모아보기</a>'
        links += '<a href="#experiment">웹 실험</a><a href="#downloads">실험 자료</a>'
    if item.get("experiment") or item["document"] in ("wsp-lab", "qwen-iterative-edit", "snapback-depth", "seu-memory", "spar-agreement", "toner-geometry"):
        links += '<a href="#experiment">웹 실험</a><a href="#downloads">실험 자료</a>'
    if item.get("sourceUrl"):
        links += f'<a href="{escape(item["sourceUrl"], quote=True)}">참고 자료</a>'
    series = next((group for group in (LESSON_SERIES, SENSOR_SERIES, THERMAL_SERIES, PRODUCE_SERIES)
                   if number in group), {})
    if number in series:
        if next_lesson := series.get(number + 1):
            next_url = escape(next_lesson["document"]) + ".html#" + candidate_anchor(next_lesson)
            links += f'<a href="{next_url}">다음 편 · {escape(next_lesson["topic"])}</a>'
    return f'''<details class="vision-reel vr-candidate" id="{candidate_anchor(item)}">
  <summary><span>{title}</span><small>{escape(label)}</small></summary><div class="vr-content">
  <p><strong>제작 방식</strong> · {escape(item["method"])}</p>
  <video controls playsinline preload="none"{poster} src="../media/vision/{escape(path + revision)}" aria-label="{title}">{track}</video>
  {vote_controls(path)}<div class="vr-links">{links}</div></div></details>'''


def candidate_panels(slug):
    items = CANDIDATES.get(slug, [])
    lab = [candidate_panel(i) for i in items if i["kind"] == "lab"]
    if not lab:
        return ""
    panels = f'<details class="vr-collection"><summary>제작 실험 {len(lab)}개 보기</summary>{"".join(lab)}</details>'
    has_lesson = any(i.get("kind") == "lesson" for i in items)
    anchor = "video-candidates" if slug in EPISODES or has_lesson else "video-explainer"
    return f'<div id="{anchor}">{panels}</div>'


def episode_details(episode):
    """A re-edited lesson keeps its original URL and vote key."""
    spec = json.loads((STUDIO / f"{episode}.json").read_text("utf-8"))
    edition = spec.get("edition", {})
    seconds = edition["seconds"] if edition else sum(s["seconds"] for s in spec["scenes"])
    return spec, edition, f"{seconds // 60}분 {seconds % 60:02}초"


def gallery_html():
    cards = []

    def card(slug, anchor, topic, title, method, path, poster, kind="lesson", duration="", number=None):
        link = f"docs/{escape(slug)}.html#{anchor}"
        thumb = (f'<img loading="lazy" decoding="async" src="media/vision/{escape(poster)}" alt="">' if poster else "")
        caption = topic + (" · " + duration if duration else "")
        series = ""
        if number:
            caption = f"{number}편 · {caption}"
        if number in LESSON_SERIES:
            series = ' data-series="34-55"'
        elif number in PRODUCE_SERIES:
            series = ' data-series="71-75"'
        elif number in THERMAL_SERIES:
            series = ' data-series="68-70"'
        elif number in SENSOR_SERIES:
            series = ' data-series="58-67"'
        return f'''<article class="video-card" data-kind="{kind}"{series}{"" if kind == "lesson" else " hidden"}><a class="video-thumb" href="{link}" tabindex="-1" aria-hidden="true">{thumb}</a>
          <small>{escape(caption)}</small><h2><a href="{link}">{escape(title)}</a></h2>
          <p>{escape(method)}</p>{vote_controls(path)}</article>'''

    candidates = [item for group in CANDIDATES.values() for item in group]
    def candidate_card(item):
        return card(item["document"], candidate_anchor(item), item["topic"], item["title"],
                    item["method"], item["file"], preview_url(item), item["kind"], item.get("duration", ""),
                    item.get("episode"))

    cards.extend(candidate_card(item) for item in candidates if item.get("kind") == "lesson")
    for slug, entries in EPISODES.items():
        for index, (episode, topic, *_) in enumerate(entries):
            spec, edition, duration = episode_details(episode)
            anchor = "video-explainer" if index == 0 else f"video-{episode}"
            cards.append(card(slug, anchor, topic, spec["title"], edition.get("method", ORIGINAL_METHOD),
                              f"{episode}/video.mp4", f"{episode}/poster.jpg", duration=duration))
    cards.extend(candidate_card(item) for item in candidates if item["kind"] == "lab")
    template = (STUDIO / "candidates/gallery.html").read_text("utf-8")
    return template.replace("<!-- video-cards -->", "\n".join(cards))


def panel_html(entry, index):
    episode, topic, prompt, options = entry
    anchor = "video-explainer" if index == 0 else f"video-{episode}"
    prefix = "vr" if index == 0 else f"vr-{episode}"
    spec, edition, duration = episode_details(episode)
    media = f"../media/vision/{episode}"
    extra = ""
    for path, label in edition.get("links", []):
        url = path if path.startswith("#") else f"{media}/{path}"
        extra += f'<a href="{escape(url)}">{escape(label)}</a>'
    choices, images = [], []
    for i, (label, explanation) in enumerate(options):
        key = "ab"[i]
        choices.append(
            f'<input class="vr-choice vr-{key}" type="radio" name="{prefix}-layer" id="{prefix}-{key}"'
            f'{" checked" if not i else ""}><label for="{prefix}-{key}">{escape(label)}</label>'
        )
        images.append(
            f'<div class="vr-view vr-view-{key}"><img width="660" height="430" loading="lazy" '
            f'src="{media}/view-{key}.jpg" alt="{escape(label)} 설명용 도식">'
            f"<p>{escape(explanation)}</p></div>"
        )
    return f'''<details class="vision-reel" id="{anchor}">
  <summary><span>영상 기반 설명 보기</span><small>{topic} · {duration}</small></summary>
  <div class="vr-content">
    <p class="vr-title">{escape(spec["title"])}</p>
    <p><strong>제작 방식</strong> · {escape(edition.get("method", ORIGINAL_METHOD))}</p>
    <div class="vr-layout">
      <video controls playsinline preload="none" data-poster="{media}/poster.jpg" width="{edition.get('width', 720)}" height="{edition.get('height', 1280)}"
             aria-label="{topic} 한국어 해설 영상" src="{media}/video.mp4">
        <track kind="captions" src="{media}/ko.vtt" srclang="ko" label="한국어">
        <a href="{media}/video.mp4">영상 파일 열기</a>
      </video>
      <fieldset class="vr-demo"><legend>{escape(prompt)}</legend>
        {"".join(choices)}
        {"".join(images)}
      </fieldset>
    </div>
    {vote_controls(f"{episode}/video.mp4")}
    <div class="vr-links"><a href="../videos.html">영상 보관함에서 내 평가 보기</a>
      <a href="{media}/script.txt">시간표와 전체 대본</a>{extra}
      <a href="{escape(spec["sourceUrl"], quote=True)}">{escape(spec["source"])}</a>
      <a href="{media}/video.mp4" download>MP4 다운로드</a></div>
  </div>
</details>'''


def insert(html, slug):
    html = re.sub(
        re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", html, flags=re.S
    )
    if slug not in VIDEO_DOCUMENTS:
        return html
    panels = "\n".join(
        panel_html(entry, index) for index, entry in enumerate(EPISODES.get(slug, []))
    )
    lessons = [candidate_panel(item) for item in CANDIDATES.get(slug, []) if item.get("kind") == "lesson"]
    if lessons and slug not in EPISODES:
        lessons = ['<div id="video-explainer">' + "".join(lessons) + '</div>']
    panels = "\n".join([*lessons, panels])
    panel = f"""{START}
<link rel="stylesheet" href="../vision-reels.css?v=3">
<script src="../vision-reels.js?v=4" defer></script>
{panels}
{candidate_panels(slug)}
{END}
"""
    before, marker, after = html.partition("</header>")
    if not marker:
        raise ValueError(f"Missing article header in {slug}")
    return before + marker + "\n" + panel + after.lstrip("\n")
