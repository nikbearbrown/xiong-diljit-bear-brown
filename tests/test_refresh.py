import copy
import re
import unittest
from pathlib import Path
from scripts.refresh import load, replay, application_stages, render

ROOT = Path(__file__).resolve().parents[1]


class DemoTest(unittest.TestCase):
    def setUp(self):
        self.scenario = load("tests/fixtures/scenario.json")
        self.history = load("tests/fixtures/history.example.json")

    def test_new_posting_is_distinct_from_an_application(self):
        result = replay(self.scenario, self.history, 1)
        self.assertEqual(result["new"], ["demo-av-102"])
        self.assertNotIn("demo-av-102", {v["posting_id"] for v in result["applications"].values()})

    def test_unverified_is_not_closed(self):
        result = replay(self.scenario, self.history, 1)
        self.assertEqual(result["unverified"], ["demo-jl-202"])
        self.assertEqual(result["explicit_closed"], [])

    def test_absent_without_status_is_still_unverified(self):
        self.scenario["days"][1]["unverified"].clear()
        self.assertEqual(replay(self.scenario, self.history, 1)["unverified"], ["demo-jl-202"])

    def test_explicit_closure_preserves_application(self):
        result = replay(self.scenario, self.history, 2)
        self.assertEqual(result["explicit_closed"], ["demo-av-101"])
        self.assertEqual(result["applications"]["demo-app-1"]["stage"], "interview_completed")

    def test_silence_then_interview_and_rejection(self):
        stages = application_stages(self.history)
        self.assertEqual(stages["demo-app-1"]["date_applied"], "2026-12-01")
        self.assertEqual(stages["demo-app-1"]["stage"], "interview_completed")
        self.assertEqual(stages["demo-app-2"]["stage"], "rejected")

    def test_reject_duplicate_events(self):
        self.history["applications"][0]["events"][1]["event_id"] = self.history["applications"][0]["events"][0]["event_id"]
        with self.assertRaises(ValueError):
            application_stages(self.history)

    def test_reject_unknown_foreign_key(self):
        self.history["applications"][0]["posting"]["posting_id"] = "not-in-fixture"
        with self.assertRaises(ValueError):
            replay(self.scenario, self.history, 1)

    def test_links_and_fiction_labels(self):
        for path in ROOT.rglob("*.md"):
            if any(part.startswith(".") or part == "out" for part in path.relative_to(ROOT).parts):
                continue
            text = path.read_text()
            self.assertRegex(text.lower(), "fictional|synthetic")
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                if not target.startswith(("https://", "#")):
                    self.assertTrue((path.parent / target.split("#")[0]).exists(), f"{path}: {target}")

    def test_refuses_nonfictional_input(self):
        self.scenario["fictional"] = False
        with self.assertRaises(ValueError):
            replay(self.scenario, self.history, 0)

    def test_render_labels_and_links(self):
        text = render(replay(self.scenario, self.history, 2))
        self.assertIn("Synthetic data only", text)
        self.assertIn("jobs/demo-av-101.md", text)
