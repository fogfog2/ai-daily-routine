"""WSP refresh safety and parity between the experiment and its publication."""

import importlib.util
import json
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

SCRIPTS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wsp", SCRIPTS / "build-wsp.py")
wsp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wsp)


def entry(key):
    return fromstring(
        f"<entry><id>http://arxiv.org/abs/{key}</id>"
        "<title>Example</title><published>2026-11-02T10:00:00Z</published></entry>"
    )


class WSPTests(unittest.TestCase):
    def test_curated_data(self):
        source = json.loads(wsp.SOURCE.read_text("utf8"))
        notes = json.loads((wsp.STORE / "briefings.json").read_text("utf8"))
        fields = json.loads((wsp.STORE / "fields.json").read_text("utf8"))
        wsp.validate(source, notes)
        wsp.validate_fields(fields)
        with self.assertRaises(ValueError):
            wsp.validate(source, notes + [dict(notes[0], id="missing")])
        with self.assertRaises(ValueError):
            wsp.validate_fields([dict(fields[0], url="javascript:alert()")])

    @patch.object(wsp.time, "sleep")
    def test_collect_each_match_only_once(self, _):
        answers = [
            (1, [entry("2611.00001v2")]),
            (1, [entry("2611.00001v2")]),
        ] + [(1, [entry("2611.00002v1")])] * (len(wsp.TERMS) - 2)
        with patch.object(wsp, "query", side_effect=answers):
            data = wsp.refresh(wsp.START)
        self.assertEqual(len(data["papers"]), 2)
        self.assertEqual(data["papers"][-1]["id"], "2611.00001")
        self.assertEqual(data["papers"][-1]["terms"], wsp.TERMS[:2])

    @patch.object(wsp.time, "sleep")
    def test_reject_partial_results_and_duplicate_versions(self, _):
        for more in ([], [entry("2611.00001v2")]):
            with (
                patch.object(
                    wsp, "query", side_effect=[(2, [entry("2611.00001v1")]), (2, more)]
                ),
                self.assertRaises(ValueError),
            ):
                wsp.refresh(wsp.START)

    def test_decision_boundary(self):
        exp = runpy.run_path(str(SCRIPTS / "vision-reels/art/wsp-lab/experiment.py"))
        for key, (fp, fn) in {
            "base": (1, 2),
            "threshold": (0, 5),
            "patch": (0, 0),
            "drift": (0, 3),
        }.items():
            data = exp["generate"]()[key]
            self.assertEqual((data["fp"], data["fn"]), (fp, fn))
            self.assertEqual(len(data["rows"]), 18)
            for row in data["rows"]:
                self.assertEqual(row["truth"], row["offset"] >= 1)
                self.assertEqual(row["reject"], row["score"] >= data["threshold"])
