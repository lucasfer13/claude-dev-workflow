"""Run: python tests/test_agent_retro.py — trace parsing and metrics of the agent-retro skill."""
import os
import pathlib
import sys
import tempfile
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


COMPACT = """## 2026-12-14 09:00 · REQUEST → PLAN
Phases: CLASSIFIED · QUESTIONS
## 2026-12-14 10:00 · PLAN → APPROVED
## 2026-12-14 16:30 · APPROVED → READY
Phases: BRANCH · RED · GREEN · QA · DOCUMENTED · REVIEWED
Criteria:
- ✔ suite 48 passed
Findings: 1 CRITICAL · 2 IMPORTANT
Fix loops: 2
Attempts: QA ✘ toolbar showed the defaults; GREEN ✘ new warning CS8618
"""


class CompactTraceTests(unittest.TestCase):
    """One block covers every phase between two gates."""

    def setUp(self):
        self.m = tm.metrics(tm.parse(COMPACT))

    def test_resolved_failures_are_charged_to_the_phase_they_name(self):
        self.assertEqual(self.m["failures"], [("qa", "QA ✘ toolbar showed the defaults"), ("build", "GREEN ✘ new warning CS8618")])

    def test_lead_time_runs_from_the_approval_to_gate_2(self):
        self.assertEqual(self.m["lead_h"], 6.5)

    def test_the_wait_for_the_user_after_gate_2_is_not_lead_time(self):
        closed = "## 2026-12-16 09:00 · READY → COMPLETED\nDone: merged\n"
        self.assertEqual(tm.metrics(tm.parse(COMPACT + closed))["lead_h"], self.m["lead_h"])
        without_gate_2 = "## 2026-12-14 10:00 · PLAN → APPROVED\n" + closed
        self.assertIsNone(tm.metrics(tm.parse(without_gate_2))["lead_h"])

    def test_a_failure_repeated_in_a_later_block_counts_once(self):
        block = "## 2026-12-14 {} · APPROVED → READY\nAttempts: QA ✘ wrong language; REVIEWED ✘ test hung\n"
        m = tm.metrics(tm.parse(block.format("16:30") + block.format("17:30")))
        self.assertEqual(m["failures"], [("qa", "QA ✘ wrong language"), ("review", "REVIEWED ✘ test hung")])

    def test_fix_loops_and_findings_are_counted(self):
        self.assertEqual((self.m["rework"], self.m["critical"], self.m["important"]), (2, 1, 2))


def closing(*lines, day="2026-12-20 10:00"):
    return "\n".join([f"## {day} · MR → COMPLETED", *lines, ""])


class LessonTests(unittest.TestCase):
    def test_lessons_keep_their_cause_and_none_gives_nothing(self):
        e = tm.parse(closing("Lesson: late-decision · style changed · show it at gate #1", "- Lesson: no cause given"))[0]
        self.assertEqual(tm.lessons(e), [("late-decision", "style changed · show it at gate #1"), ("other", "no cause given")])
        self.assertEqual(tm.lessons(tm.parse(closing("Lesson: none"))[0]), [])

    def test_report_groups_them_by_cause(self):
        devs = {k: tm.metrics(tm.parse(closing(f"Lesson: {c} · x"))) for k, c in [("a", "rework"), ("b", "environment"), ("c", "rework")]}
        lines = [l for l in tm.report(devs, "x", "y").splitlines() if l.endswith(": x")]
        self.assertEqual(lines, ["- [environment] b: x", "- [rework] a: x", "- [rework] c: x"])


class DueTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, tm, "STATE", tm.STATE)
        tm.STATE = pathlib.Path(tmp.name)
        for folder in ("repo", "_retro"):
            (tm.STATE / folder).mkdir()

    def trace(self, name, text):
        (tm.STATE / "repo" / f"{name}.trace.md").write_text(text, encoding="utf-8")

    def test_counts_closures_with_lessons_even_none_and_skips_the_rest(self):
        self.trace("1", closing("Lesson: none"))
        self.trace("2", closing("Lesson: rework · x") + closing("Lesson: rework · y"))
        self.trace("3", closing("Done: closed before lessons existed"))
        self.assertEqual(tm.closed_since_retro(), 2)

    def test_a_saved_retro_restarts_the_count_and_last_run_does_not(self):
        self.trace("1", closing("Lesson: none", day="2026-12-20 10:00"))
        self.trace("2", closing("Lesson: none", day="2026-12-20 18:00"))
        (tm.STATE / "_retro" / "last-run.md").write_text("x")
        self.assertEqual(tm.closed_since_retro(), 2)
        retro = tm.STATE / "_retro" / "2026-12-20.md"
        retro.write_text("x")
        noon = tm.datetime(2026, 12, 20, 12).timestamp()
        os.utime(retro, (noon, noon))
        self.assertEqual(tm.closed_since_retro(), 1)


if __name__ == "__main__":
    unittest.main()
