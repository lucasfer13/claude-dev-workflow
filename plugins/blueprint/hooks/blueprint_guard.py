"""Blueprint hooks: what the user approved changes only after going back to draft; tasks wait for the approval."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "skills" / "blueprint" / "scripts"))
sys.dont_write_bytecode = True
from blueprint_lint import approved_hash, lint, read, split  # noqa: E402


def answer(event, **fields):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, **fields}}))
    sys.exit(0)


def deny(reason):
    answer("PreToolUse", permissionDecision="deny", permissionDecisionReason=reason)


def after_edit(inp, current):
    if "content" in inp:
        return inp["content"].replace("\r\n", "\n")
    text = current or ""
    for e in inp.get("edits") or [inp]:
        old, new = (e.get(k, "").replace("\r\n", "\n") for k in ("old_string", "new_string"))
        text = text.replace(old, new, -1 if e.get("replace_all") else 1)
    return text


def check_pre(path, inp):
    root = path.parent
    blueprint, design = read(root / "BLUEPRINT.md"), read(root / "DESIGN.md")
    fm = split(blueprint)[0]
    approved = fm.get("status") == "approved"
    if path.name == "TASKS.md":
        if blueprint is not None and not approved and not path.exists():
            deny("Tasks are written after the user approves the blueprint (blueprint_lint.py <folder> --approve).")
        return
    new = after_edit(inp, read(path))
    if path.name == "BLUEPRINT.md":
        new_fm = split(new)[0]
        if new_fm.get("status") == "approved" and not approved or \
                new_fm.get("approved_hash", "null") != fm.get("approved_hash", "null"):
            deny("The approval is recorded only by `blueprint_lint.py <folder> --approve`, after the user approves.")
        if new_fm.get("status") != "approved":
            return
        blueprint = new
    else:
        design = new
    if approved and approved_hash(blueprint, design) != fm.get("approved_hash"):
        deny("The user approved this content. Notes go under `## Learned` in BLUEPRINT.md; to change a decision, set "
             "`status: draft` there first, edit, and ask for approval again.")


def main():
    try:
        payload = json.load(sys.stdin.buffer)
    except ValueError:
        return
    inp = payload.get("tool_input") or {}
    path = pathlib.Path(inp.get("file_path") or "")
    parts = [p.lower() for p in path.parts]
    if path.name not in ("BLUEPRINT.md", "DESIGN.md", "TASKS.md") or \
            not any(parts[i:i + 2] == ["docs", "blueprint"] for i in range(len(parts))):
        return
    if path.name != "BLUEPRINT.md" and not (path.parent / "BLUEPRINT.md").exists():
        return
    if payload.get("hook_event_name") != "PostToolUse":
        check_pre(path, inp)
        return
    errors = lint(path.parent, quick=True)
    if errors:
        answer("PostToolUse", additionalContext="blueprint lint:\n" + "\n".join(errors[:15]))


if __name__ == "__main__":
    main()
