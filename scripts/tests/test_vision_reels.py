"""The nightly sync must retain each published reel once and preserve the article body."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vision_reels import CANDIDATES, EPISODES, STUDIO, candidate_anchor, gallery_html, insert, registered

ARTICLE = '<header class="masthead"><h1>제목</h1></header>\n<dl class="spec"></dl>\n<section>본문</section>'


class VisionReelsTest(unittest.TestCase):
    def test_sync_is_idempotent_and_keeps_existing_content(self):
        for slug in EPISODES:
            with self.subTest(slug=slug):
                result = insert(ARTICLE, slug)
                self.assertEqual(insert(result, slug), result)
                self.assertEqual(result.count('id="video-explainer"'), 1)
                self.assertEqual(
                    result.count('class="vision-reel"'), len(EPISODES[slug])
                )
                self.assertEqual(result.count('src="../vision-reels.js'), 1)
                for entry in EPISODES[slug]:
                    self.assertEqual(
                        result.count(f'src="../media/vision/{entry[0]}/video.mp4"'), 1
                    )
                self.assertTrue(result.startswith(ARTICLE.split("\n")[0]))
                self.assertTrue(result.endswith(ARTICLE.split("\n", 1)[1]))

    def test_unpublished_article(self):
        self.assertEqual(insert(ARTICLE, "embeddings"), ARTICLE)

    def test_flashattention_keeps_original_vote_key_and_narrated_edition(self):
        panel = insert(ARTICLE, "flash-attention")
        for html in (panel, gallery_html()):
            self.assertEqual(html.count('data-video-id="flashattention-online/video.mp4"'), 1)
            self.assertIn("FlashAttention · 2분 49초", html)
            self.assertIn("Supertonic 3 한국어 F2", html)
        self.assertIn('width="1080" height="1920"', panel)
        for name in ("ko.vtt", "script.txt", "flashattention.pdf", "experiment.zip"):
            self.assertIn(f"flashattention-online/{name}", panel)

    def test_only_lessons_can_be_added_to_the_publication_catalog(self):
        catalog = json.loads((STUDIO / "candidates/catalog.json").read_text("utf-8"))
        self.assertTrue(catalog)
        self.assertTrue(all(item["kind"] == "lesson" for item in catalog))
        gallery = gallery_html()
        self.assertNotIn('value="example"', gallery)
        self.assertNotIn('data-kind="example"', gallery)
        self.assertNotIn('planned-candidates/', gallery)
        self.assertFalse(any(path.startswith("planned-candidates/") for path in registered))
        self.assertEqual(gallery.count('data-kind="lab"'), 50)
        for slug in CANDIDATES:
            self.assertNotIn('planned-candidates/', insert(ARTICLE, slug))

    def test_each_video_has_one_vote_group_and_a_gallery_link(self):
        gallery = gallery_html()
        self.assertEqual(gallery.count('data-video-id='), len(registered))
        for slug, candidates in CANDIDATES.items():
            article = insert(ARTICLE, slug)
            self.assertEqual(insert(article, slug), article)
            for item in candidates:
                with self.subTest(path=item["file"]):
                    group = f'data-video-id="{item["file"]}"'
                    self.assertEqual(article.count(group), 1)
                    self.assertEqual(gallery.count(group), 1)
                    self.assertIn(f'docs/{slug}.html#{candidate_anchor(item)}', gallery)

    def test_sensor_lessons_are_a_separate_playable_sequence(self):
        lab = {item["episode"]: item for group in CANDIDATES.values() for item in group
               if item.get("episode") in range(58, 68)}
        self.assertEqual(sorted(lab), list(range(58, 68)))
        self.assertEqual(gallery_html().count('data-series="58-67"'), 10)
        for number, item in lab.items():
            page = insert(ARTICLE, item["document"])
            self.assertIn('videos.html?series=58-67', page)
            self.assertIn('href="#experiment"', page)
            self.assertNotIn('series=34-55', page)
            if number < 67:
                self.assertIn(candidate_anchor(lab[number+1]), page)
            else:
                self.assertNotIn("다음 편 ·", page)

    def test_series_preserves_all_full_lessons_and_captions(self):
        lessons = [item for group in CANDIDATES.values() for item in group if item.get("episode") in range(34, 56)]
        self.assertEqual(sorted(item["episode"] for item in lessons), list(range(34, 56)))
        gallery = gallery_html()
        self.assertEqual(gallery.count('data-series="34-55"'), 22)
        for item in lessons:
            with self.subTest(episode=item["episode"]):
                self.assertEqual(item["kind"], "lesson")
                self.assertTrue(item["transcript"] and item["preview"])
                self.assertTrue(item["sourceUrl"].startswith("https://"))
                key = item["file"].split("/")[0]
                article = insert(ARTICLE, item["document"])
                self.assertEqual(article.count('id="video-explainer"'), 1)
                self.assertIn(candidate_anchor(item), article)
                self.assertIn(f"{key}/ko.vtt", article)
                self.assertIn(f"{key}/script.txt", article)

    def test_thermal_series(self):
        from vision_reels import THERMAL_SERIES
        self.assertEqual(sorted(THERMAL_SERIES), [68, 69, 70])
        gallery = gallery_html()
        self.assertEqual(gallery.count('data-series="68-70"'), 3)
        self.assertIn('<option value="68-70">', gallery)
        for n, item in THERMAL_SERIES.items():
            page = insert(ARTICLE, item["document"])
            for target in ['../videos.html?series=68-70', '#experiment', '#downloads']:
                self.assertIn(f'href="{target}"', page)
            if n < 70:
                self.assertIn(candidate_anchor(THERMAL_SERIES[n + 1]), page)
            else:
                self.assertNotIn("다음 편 ·", page)

    def test_produce_series(self):
        from vision_reels import PRODUCE_SERIES
        self.assertEqual(sorted(PRODUCE_SERIES), [71, 72, 73, 74, 75])
        gallery = gallery_html()
        self.assertEqual(gallery.count('data-series="71-75"'), 5)
        self.assertIn('<option value="71-75">', gallery)
        for n, item in PRODUCE_SERIES.items():
            page = insert(ARTICLE, item["document"])
            for target in ['../videos.html?series=71-75', '#experiment', '#downloads']:
                self.assertIn(f'href="{target}"', page)
            if n < 75:
                self.assertIn(candidate_anchor(PRODUCE_SERIES[n + 1]), page)
            else:
                self.assertNotIn("다음 편 ·", page)
