from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docs.gen_practice import LESSONS
from docs.extensions import extend
from docs.verify_lessons import verify, PAGES

class LessonTests(unittest.TestCase):
    def test_examples(self):
        for lesson in LESSONS:
            with self.subTest(slug=lesson.slug):
                self.assertIn("assert ", lesson.code)
                # Only the examples authored in the local generator are executed.
                exec(compile(lesson.code, lesson.slug, "exec"), {})

    def test_extension_is_idempotent(self):
        source = "<footer>source</footer>"
        once = extend(source, "dino-self-distillation")
        self.assertEqual(extend(once, "dino-self-distillation"), once)
        self.assertEqual(extend(source, "other"), source)

    @unittest.skipUnless((PAGES / "data/artifacts.json").exists(), "Requires the companion checkout")
    def test_published_lessons(self):
        verify()
