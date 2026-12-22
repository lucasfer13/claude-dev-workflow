"""Run: python tests/test_blueprint.py -- lint and guard of the blueprint plugin on a throwaway blueprint."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

PLUGIN = pathlib.Path(__file__).resolve().parent.parent / "plugins" / "blueprint"
LINT = PLUGIN / "skills" / "blueprint" / "scripts" / "blueprint_lint.py"
GUARD = PLUGIN / "hooks" / "blueprint_guard.py"

BLUEPRINT = """---
kind: project
ui: true
status: draft
approved_hash: null
---
# Shelf

## Idea
A shelf for my books.

## Architecture
One static site.

## Learned
"""
TASKS = """# Tasks

## Delivery 1 · Skeleton
### T-1 · Site online
- **Status:** todo
- **Depends on:** none
- **Goal:** an empty page is deployed.
- **Acceptance:**
  - Given a push, when CI ends, then the page is online.

### T-2 · List books
- **Status:** todo
- **Depends on:** T-1
- **Goal:** the list shows real books.
- **Acceptance:**
  - Given three books, when I open the page, then I see three.

## Later
- T-3 · Search · after T-2
"""


class Base(unittest.TestCase):
    def setUp(self):
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="bp-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        self.root = tmp / "docs" / "blueprint" / "shelf"
        self.root.mkdir(parents=True)
        self.put("BLUEPRINT.md", BLUEPRINT)
        self.put("DESIGN.md", "# Design\n\n## Direction\nPaper and ink.\n")

    def put(self, name, text):
        (self.root / name).write_bytes(text.encode("utf-8"))

    def get(self, name):
        return (self.root / name).read_bytes().decode("utf-8")

    def sub(self, name, old, new):
        text = self.get(name)
        self.assertIn(old, text)
        self.put(name, text.replace(old, new, 1))

    def lint(self, *args):
        p = subprocess.run([sys.executable, str(LINT), str(self.root), *args], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.stderr, "")
        return p.returncode, p.stdout

    def approve(self):
        rc, out = self.lint("--approve")
        self.assertEqual(rc, 0, out)

    def guard(self, name, event="PreToolUse", **inp):
        payload = {"hook_event_name": event, "tool_name": "Write" if "content" in inp else "Edit",
                   "tool_input": {"file_path": str(self.root / name), **inp}}
        p = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.stderr, "")
        out = json.loads(p.stdout)["hookSpecificOutput"] if p.stdout.strip() else {}
        return out.get("permissionDecision") or out.get("additionalContext") or "pass"


class Lint(Base):
    def test_complete_blueprint_is_clean(self):
        self.put("TASKS.md", TASKS)
        self.assertEqual(self.lint(), (0, "OK\n"))

    def test_incomplete_blueprint_cannot_be_approved(self):
        for old, new, code in (("One static site.", "", "empty-section"), ("One static site.", "TBD", "placeholder")):
            with self.subTest(code):
                self.put("BLUEPRINT.md", BLUEPRINT.replace(old, new))
                rc, out = self.lint("--approve")
                self.assertEqual(rc, 1)
                self.assertIn(code, out)
                self.assertIn("status: draft", self.get("BLUEPRINT.md"))

    def test_ui_without_design_fails(self):
        (self.root / "DESIGN.md").unlink()
        self.assertIn("no-design", self.lint()[1])
        self.sub("BLUEPRINT.md", "ui: true", "ui: false")
        self.assertEqual(self.lint()[0], 0)

    def test_change_after_approval_is_reported(self):
        self.approve()
        self.assertEqual(self.lint()[0], 0)
        self.sub("DESIGN.md", "Paper", "Neon")
        self.assertIn("approved-changed", self.lint()[1])

    def test_learned_notes_and_line_endings_keep_the_approval(self):
        self.approve()
        self.put("BLUEPRINT.md", self.get("BLUEPRINT.md").replace("## Learned\n", "## Learned\n- the CDN caches for an hour\n").replace("\n", "\r\n"))
        self.assertEqual(self.lint()[0], 0)

    def test_broken_tasks(self):
        cases = (("- **Status:** todo", "- **Status:** almost", "task-status"),
                 ("- **Goal:** an empty page is deployed.\n", "", "task-incomplete"),
                 ("  - Given a push, when CI ends, then the page is online.\n", "", "task-incomplete"),
                 ("Depends on:** T-1", "Depends on:** T-9", "unknown-dependency"),
                 ("Depends on:** none", "Depends on:** T-2", "dependency-cycle"),
                 ("### T-2 ·", "### T-1 ·", "duplicate-task"))
        for old, new, code in cases:
            with self.subTest(code):
                self.put("TASKS.md", TASKS.replace(old, new, 1))
                rc, out = self.lint()
                self.assertEqual(rc, 1)
                self.assertIn(code, out)


class Guard(Base):
    def test_draft_is_free_to_edit(self):
        self.assertEqual(self.guard("BLUEPRINT.md", old_string="One static", new_string="Two static"), "pass")

    def test_approval_cannot_be_written_by_hand(self):
        self.assertEqual(self.guard("BLUEPRINT.md", old_string="status: draft", new_string="status: approved"), "deny")
        self.assertEqual(self.guard("BLUEPRINT.md", content=BLUEPRINT.replace("hash: null", "hash: abc")), "deny")

    def test_approved_content_is_locked_until_back_to_draft(self):
        self.approve()
        self.assertEqual(self.guard("BLUEPRINT.md", old_string="One static", new_string="Two static"), "deny")
        self.assertEqual(self.guard("DESIGN.md", old_string="Paper", new_string="Neon"), "deny")
        self.assertEqual(self.guard("BLUEPRINT.md", old_string="## Learned\n", new_string="## Learned\n- slow CDN\n"), "pass")
        self.assertEqual(self.guard("BLUEPRINT.md", old_string="status: approved", new_string="status: draft"), "pass")

    def test_tasks_wait_for_the_approval(self):
        self.assertEqual(self.guard("TASKS.md", content=TASKS), "deny")
        self.approve()
        self.assertEqual(self.guard("TASKS.md", content=TASKS), "pass")

    def test_broken_tasks_are_reported_after_writing(self):
        self.approve()
        self.put("TASKS.md", TASKS.replace("T-1\n", "T-9\n", 1))
        self.assertIn("unknown-dependency", self.guard("TASKS.md", event="PostToolUse", content=""))

    def test_other_files_and_old_blueprints_are_ignored(self):
        self.assertEqual(self.guard("NOTES.md", content="x"), "pass")
        (self.root / "BLUEPRINT.md").unlink()
        self.assertEqual(self.guard("DESIGN.md", content="x"), "pass")


if __name__ == "__main__":
    unittest.main()
