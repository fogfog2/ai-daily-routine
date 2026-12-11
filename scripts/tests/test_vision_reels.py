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

    def test_previews_have_one_edition_and_spoken_copy_for_each_condition(self):
        scripts = json.loads((STUDIO / "candidates/narration-ko.json").read_text("utf-8"))
        selected = set()
        for path in registered:
            if not path.startswith("planned-candidates/"):
                continue
            episode = path.split("/")[1]
            with self.subTest(episode=episode):
                self.assertNotIn(episode, selected)
                self.assertIn(Path(path).name, ("step.mp4", "compare.mp4"))
                selected.add(episode)
                self.assertEqual(len(scripts[episode]), 2)
                for sentences in scripts[episode]:
                    self.assertTrue(sentences and all(s.strip() for s in sentences))
                self.assertNotRegex(" ".join(sum(scripts[episode], [])), r"[=()\d]")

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
