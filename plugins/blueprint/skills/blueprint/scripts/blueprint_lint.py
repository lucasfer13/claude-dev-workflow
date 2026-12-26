"""Checks for a blueprint folder (BLUEPRINT.md, DESIGN.md, TASKS.md).

  blueprint_lint.py <folder>            exit 1 on errors
  blueprint_lint.py <folder> --approve  lint, then record the user's approval in BLUEPRINT.md
"""
import hashlib
import pathlib
import re
import sys

STATUSES = {"todo", "doing", "done", "dropped"}
PLACEHOLDER_RE = re.compile(r"\bTBD\b|<fill[^>]*>")
TASK_RE = re.compile(r"^### (T-\d+)\b")
LATER_RE = re.compile(r"^- (T-\d+) ·")


def read(path):
    try:
        return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except OSError:
        return None


def split(text):
    """(frontmatter dict, body)"""
    text = (text or "").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    pairs = (line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    return {k.strip(): v.split(" #")[0].strip() for k, v in pairs}, text[m.end():]


def sections(body):
    """[(title, content)] of the '## ' sections."""
    parts = re.split(r"(?m)^## (.+)$", body)
    return list(zip((t.strip() for t in parts[1::2]), parts[2::2]))


def approved_hash(blueprint, design):
    """Everything the user approved: both documents, except the Learned notes."""
    body = re.sub(r"(?ms)^## Learned\b.*?(?=^## |\Z)", "", split(blueprint)[1])
    text = "\n".join(line.rstrip() for line in (body.strip() + "\n\f\n" + (design or "").replace("\r\n", "\n").strip()).splitlines())
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def field(block, name):
    m = re.search(rf"(?ms)^- \*\*{name}:\*\*(.*?)(?=^- \*\*|\Z)", block)
    return m.group(1).strip() if m else ""


def lint_tasks(text):
    out, deps = [], {}
    for block in re.split(r"(?m)^(?=##+ )", text):
        m = TASK_RE.match(block)
        found = [(m.group(1), block)] if m else [
            (x.group(1), line) for line in block.splitlines() for x in [LATER_RE.match(line)] if x]
        for task, content in found:
            if task in deps:
                out.append(f"duplicate-task {task} is defined twice")
            after = field(content, "Depends on") if m else content.partition("after ")[2]
            deps[task] = [d for d in re.findall(r"T-\d+", after)]
            if m:
                if field(content, "Status").split(" ")[0] not in STATUSES:
                    out.append(f"task-status {task}: use {', '.join(sorted(STATUSES))}")
                missing = [f for f in ("Goal", "Acceptance") if not field(content, f)]
                if missing:
                    out.append(f"task-incomplete {task} has no {' or '.join(missing)}")
    for task, needs in deps.items():
        out += [f"unknown-dependency {task} depends on {d}, which does not exist" for d in needs if d not in deps]
    done = set()
    while True:
        ready = {t for t, needs in deps.items() if t not in done and all(d in done or d not in deps for d in needs)}
        if not ready:
            break
        done |= ready
    stuck = sorted(set(deps) - done)
    if stuck:
        out.append(f"dependency-cycle among {', '.join(stuck)}")
    return out


def lint(root, quick=False):
    """quick: only what must hold while documents are still being written."""
    blueprint, design, tasks = (read(root / n) for n in ("BLUEPRINT.md", "DESIGN.md", "TASKS.md"))
    if blueprint is None:
        return [f"no-blueprint {root} has no BLUEPRINT.md"]
    out = []
    fm, body = split(blueprint)
    if fm.get("status") == "approved" and fm.get("approved_hash") != approved_hash(blueprint, design):
        out.append("approved-changed content differs from what the user approved: set status: draft and ask again")
    if not quick:
        if fm.get("ui") != "false" and design is None:
            out.append("no-design ui is not false and DESIGN.md is missing")
        for name, text in (("BLUEPRINT.md", body), ("DESIGN.md", design or "")):
            for title, content in sections(text):
                if not content.strip() and title != "Learned":
                    out.append(f"empty-section {name} · {title}: write it or delete the heading")
                if PLACEHOLDER_RE.search(content):
                    out.append(f"placeholder {name} · {title}")
    return out + (lint_tasks(tasks) if tasks is not None else [])


def approve(root):
    path = root / "BLUEPRINT.md"
    text = read(path)
    new = approved_hash(text, read(root / "DESIGN.md"))
    text = re.sub(r"(?m)^status:.*$", "status: approved", text, count=1)
    text = re.sub(r"(?m)^approved_hash:.*$", f"approved_hash: {new}", text, count=1)
    if split(text)[0].get("approved_hash") != new or split(text)[0].get("status") != "approved":
        return ["frontmatter BLUEPRINT.md needs status and approved_hash"]
    path.write_bytes(text.encode("utf-8"))
    return []


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    root = pathlib.Path(args[0])
    errors = lint(root)
    if "--approve" in argv:
        errors = [e for e in errors if not e.startswith("approved-changed")] or approve(root)
    print("\n".join(errors) if errors else "OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
