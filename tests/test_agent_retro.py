"""Run: python tests/test_agent_retro.py — trace parsing and metrics of the agent-retro skill."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "plugins" / "dev-workflow" / "skills" / "agent-retro" / "scripts"))
import trace_metrics as tm  # noqa: E402

TRACE = """## 2026-12-11 12:05 · VALIDATION → FIXING
Criteria:
 ✘ toolbar still shows the defaults
 ✔ menu entry
## 2026-11-23 · GATE #1 → APPROVED (PROJ-12 enricher)
Done: plan v2
## 2026-11-08T15:45 · REVIEW → WAITING_FOR_MR_APPROVAL
Hecho: reviewer 1 CRITICAL / 2 IMPORTANT
## 2026-09-29 16:07 REVIEW_FIX → RE-REVIEW · reviewer 0 CRITICAL/IMPORTANT
Attempts: 1 (quality loop 1/2)
"""


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.entries = tm.parse(TRACE)

    def test_every_header_variant_is_an_entry(self):
        self.assertEqual([e.day for e in self.entries], ["2026-12-11", "2026-11-23", "2026-11-08", "2026-09-29"])
        self.assertEqual([e.time for e in self.entries], ["12:05", None, "15:45", "16:07"])

    def test_inline_body_after_a_dot_is_body_not_a_step(self):
        self.assertEqual(self.entries[3].steps, ["REVIEW_FIX", "RE-REVIEW"])


class BucketTests(unittest.TestCase):
    def test_spellings_of_the_same_phase_share_a_bucket(self):
        for step in ["GATE #2", "GATE_2", "GATE2", "WAITING_FOR_MR_APPROVAL"]:
            self.assertEqual(tm.bucket(step), "gate2", step)
        for step in ["GATE #1", "GATE_1", "REAPPROVED"]:
            self.assertEqual(tm.bucket(step), "gate1", step)

    def test_qualifier_in_parentheses_is_ignored(self):
        self.assertEqual(tm.bucket("GATE #2 (PROJ-13 photo names)"), "gate2")

    def test_unknown_step_is_reported_not_guessed(self):
        self.assertIsNone(tm.bucket("ZEBRA"))


class MetricTests(unittest.TestCase):
    def setUp(self):
        self.m = tm.metrics(tm.parse(TRACE))

    def test_failure_is_charged_to_the_phase_being_closed(self):
        self.assertEqual(self.m["failures"], [("qa", "✘ toolbar still shows the defaults")])

    def test_findings_add_up_and_a_clean_review_counts_zero(self):
        self.assertEqual((self.m["critical"], self.m["important"], self.m["reviews"]), (1, 2, 2))

    def test_findings_line_wins_over_free_text(self):
        e = tm.parse("## 2026-12-14 10:00 · DOCUMENTED → REVIEWED\nFindings: 0 CRITICAL · 3 IMPORTANT\nno CRITICAL\n")[0]
        self.assertEqual(tm.findings(e), (0, 3))

    def test_rework_and_attempts(self):
        self.assertEqual((self.m["rework"], self.m["attempts"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
