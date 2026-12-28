"""Workflow metrics from the dev-state traces: lessons, failures per phase, review loops, findings, plan changes, lead time.

Usage: python trace_metrics.py <from YYYY-MM-DD> <to YYYY-MM-DD> [--exclude <glob>]...
       python trace_metrics.py --due    whether enough developments closed since the last saved retro
--exclude skips traces whose "<repo-key>/<id>" or repo key matches the glob; blueprint traces are always skipped.
"""
import fnmatch
import re
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

HOME = Path.home() / ".claude"
STATE = HOME / "dev-state"
HEADER = re.compile(r"^## (\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}))?\s*(?:·\s*)?(.*)$")
ARROW = re.compile(r"\s*(?:→|->)\s*")

# Order matters: the first bucket whose pattern matches a step wins.
BUCKETS = [
    ("blocked", r"BLOCK|BLOQUEAD|DRIFT|CONFLICT"),
    ("waiting", r"WAITING_(USER|BASE)"),
    ("gate2", r"GATE\s*#?_?2|WAITING_FOR_MR|^READY"),
    ("gate1", r"GATE\s*#?_?1|^APPROVED|REAPPROVED|WAITING_FOR_PLAN"),
    ("review", r"REVIEW|FIX LOOP|QUALITY|^FIX(ED|ES)?$"),
    ("qa", r"\bQA|VALIDAT|LIVE_"),
    ("closed", r"MERGE|CLOSED|COMPLETED|DONE|CANCELLED|RESUELTA"),
    ("mr", r"\bMR\b|MR_|_MR|REVISION|VERSION"),
    ("docs", r"DOCUMENT"),
    ("build", r"RED|GREEN|TDD|IMPLEMENT|BRANCH|REFACTOR|FIXING|BUILD|SCHEMA|DATA|WAVE|SPIKE|^[DPS]\d"),
    ("design", r"ARCHITECT|QUESTION|PLAN|CHANGE|RECLASSIF"),
    ("context", r"WORK_ITEM|TASK_CONTEXT|CONTEXT|START|REQUEST|CLASSIF|RESEARCH"),
]
REWORK = re.compile(r"RE-?_?REVIEW|REVIEW_FIX|FIX LOOP|\bFIX(ED|ES)?\b.*LOOP|QUALITY_LOOP", re.I)
PLAN_CHANGE = re.compile(r"CHANGE|REAPPROVED|PLAN_REVISION|DRIFT", re.I)
CRITICAL = re.compile(r"\b(\d{1,2}) ?CRIT(?:ICAL)?\b")
IMPORTANT = re.compile(r"\b(\d{1,2}) ?IMP(?:ORTANT)?\b")
FIX_LOOPS = re.compile(r"^(?:Fix loops|Rondas de arreglo): (\d+)", re.M)
ATTEMPTS = re.compile(r"^(?:Attempts|Intentos):\s*")
LESSON = re.compile(r"^\s*(?:- )?Lesson:\s*(.+?)\s*$", re.M)
RETRO_FILE = re.compile(r"\d{4}-\d{2}(-\d{2})?\.md")
RETRO_EVERY = 5
FINDINGS_LINE = re.compile(r"^(?:Findings|Hallazgos): (\d+) CRITICAL · (\d+) IMPORTANT", re.M)


def bucket(step):
    s = re.sub(r"\(.*?\)", "", step).strip().upper()
    for name, pattern in BUCKETS:
        if re.search(pattern, s):
            return name
    return None


@dataclass
class Entry:
    day: str
    time: str | None
    steps: list
    body: list = field(default_factory=list)

    @property
    def text(self):
        return "\n".join([" → ".join(self.steps)] + self.body)

    @property
    def stamp(self):
        return datetime.strptime(f"{self.day} {self.time or '00:00'}", "%Y-%m-%d %H:%M")


def parse(text):
    entries = []
    for line in text.splitlines():
        m = HEADER.match(line)
        if m:
            title = m.group(3).split(" · ")[0]
            steps = [s for s in ARROW.split(title) if s.strip()]
            entries.append(Entry(m.group(1), m.group(2), steps))
            entries[-1].body.extend(m.group(3).split(" · ")[1:])
        elif entries:
            entries[-1].body.append(line)
    return entries


def failures(entry):
    """✘ lines of an entry, charged to the phase an `Attempts:` item names, else to the one being closed (first step)."""
    default = bucket(entry.steps[0]) if entry.steps else None
    found = []
    for line in entry.text.splitlines():
        if "✘" not in line:
            continue
        if ATTEMPTS.match(line):
            items = [i.strip() for i in ATTEMPTS.sub("", line).split(";") if "✘" in i]
            found += [(bucket(i.split("✘")[0]) or default, i) for i in items]
        else:
            found.append((default, line.strip(" -")))
    return found


def findings(entry):
    t = entry.text
    exact = FINDINGS_LINE.search(t)
    if exact:
        return int(exact.group(1)), int(exact.group(2))
    if not re.search(r"review", t, re.I):
        return None
    if re.search(r"sin CRITICAL|no CRITICAL|0 CRIT", t, re.I) and not IMPORTANT.search(t.replace("0 IMPORTANT", "")):
        return 0, 0
    c, i = CRITICAL.search(t), IMPORTANT.search(t)
    return (int(c.group(1)) if c else 0, int(i.group(1)) if i else 0) if (c or i) else None


def lessons(entry):
    """(cause, text) of each lesson; `Lesson: none` gives nothing."""
    found = []
    for line in LESSON.findall(entry.text):
        cause, _, text = line.partition(" · ")
        if text:
            found.append((cause.strip().lower(), text))
        elif cause.lower() != "none":
            found.append(("other", cause))
    return found


def closed_since_retro():
    """Developments with a lesson line, `none` included, written after the last saved retro."""
    saved = [f.stat().st_mtime for f in (STATE / "_retro").glob("*.md") if RETRO_FILE.fullmatch(f.name)]
    last = datetime.fromtimestamp(max(saved)) if saved else datetime.min
    return sum(
        any(e.stamp > last and LESSON.search(e.text) for e in parse(f.read_text(encoding="utf-8", errors="replace")))
        for f in STATE.glob("*/*.trace.md")
    )


def metrics(entries):
    stamps = defaultdict(list)
    for e in entries:
        for s in e.steps:
            stamps[bucket(s)].append(e.stamp)
    lead = None
    # Only an entry that ends in READY: the one that starts there is written after the user answers.
    ready = [e.stamp for e in entries if e.steps and bucket(e.steps[-1]) == "gate2"]
    if stamps["gate1"] and ready:
        g1, g2 = min(stamps["gate1"]), max(ready)
        lead = (g2 - g1).total_seconds() / 3600 if g2 >= g1 else None
    found = [f for f in map(findings, entries) if f]
    return {
        "entries": len(entries),
        "failures": list(dict.fromkeys(f for e in entries for f in failures(e))),
        "lessons": [l for e in entries for l in lessons(e)],
        "attempts": sum(1 for e in entries for l in e.body if l.strip().startswith(("Attempts", "Intentos"))),
        "rework": sum(1 for e in entries if REWORK.search(" ".join(e.steps)))
        + sum(int(n) for e in entries for n in FIX_LOOPS.findall(e.text)),
        "plan_changes": sum(1 for e in entries if PLAN_CHANGE.search(" ".join(e.steps))),
        "critical": sum(c for c, _ in found),
        "important": sum(i for _, i in found),
        "reviews": len(found),
        "lead_h": lead,
        "closed": bool(stamps["closed"]),
        "unknown": sorted({s.strip() for e in entries for s in e.steps if bucket(s) is None}),
    }


def load(start, end, patterns=()):
    devs = {}
    for f in sorted(STATE.glob("*/*.trace.md")):
        rel = f"{f.parent.name}/{f.name[:-len('.trace.md')]}"
        if f.name.startswith("blueprint-") or any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(f.parent.name, p) for p in patterns):
            continue
        entries = [e for e in parse(f.read_text(encoding="utf-8", errors="replace")) if start <= e.day <= end]
        if entries:
            devs[rel] = metrics(entries)
    return devs


def report(devs, start, end):
    out = [f"# Workflow metrics · {start} → {end}", ""]
    if not devs:
        return "\n".join(out + ["No traces in the range."])
    leads = [d["lead_h"] for d in devs.values() if d["lead_h"] is not None]
    fails = Counter(b or "unclassified" for d in devs.values() for b, _ in d["failures"])
    n = len(devs)
    out += [
        f"Developments: {n} · closed {sum(d['closed'] for d in devs.values())}",
        f"✘ total: {sum(fails.values())} · per development {sum(fails.values()) / n:.1f}",
        f"With review rework: {sum(1 for d in devs.values() if d['rework'])}/{n}"
        f" · total loops {sum(d['rework'] for d in devs.values())}",
        f"Reviews with counts: {sum(d['reviews'] for d in devs.values())}"
        f" · CRITICAL {sum(d['critical'] for d in devs.values())}"
        f" · IMPORTANT {sum(d['important'] for d in devs.values())}",
        f"Plan changes after approval: {sum(d['plan_changes'] for d in devs.values())}"
        f" in {sum(1 for d in devs.values() if d['plan_changes'])} developments",
        f"Gate #1 → gate #2 (median): {statistics.median(leads):.1f} h over {len(leads)}" if leads else
        "Gate #1 → gate #2: no dated pairs",
        f"`Attempts:` lines: {sum(d['attempts'] for d in devs.values())}",
        "", "## ✘ per phase", "",
    ]
    out += [f"- {b}: {c}" for b, c in fails.most_common()]
    out += ["", "## Per development", "", "| Development | Entries | ✘ | Review loops | CRIT/IMP | Plan changes | G1→G2 h |",
            "|---|---|---|---|---|---|---|"]
    for k, d in sorted(devs.items(), key=lambda kv: -len(kv[1]["failures"])):
        lead = f"{d['lead_h']:.1f}" if d["lead_h"] is not None else "–"
        out.append(f"| {k} | {d['entries']} | {len(d['failures'])} | {d['rework']} | {d['critical']}/{d['important']}"
                   f" | {d['plan_changes']} | {lead} |")
    noted = sorted((cause, k, text) for k, d in devs.items() for cause, text in d["lessons"])
    if noted:
        out += ["", "## Lessons by cause", ""] + [f"- [{cause}] {k}: {text}" for cause, k, text in noted]
    out += ["", "## ✘ reasons (for the retro)", ""]
    for k, d in devs.items():
        for b, line in d["failures"]:
            out.append(f"- [{b or '?'}] {k}: {line[:140]}")
    unknown = sorted({(k, s) for k, d in devs.items() for s in d["unknown"]})
    if unknown:
        out += ["", "## UNCLASSIFIED", ""] + [f"- {k}: {s}" for k, s in unknown]
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    argv, args, excludes = sys.argv[1:], [], []
    while argv:
        a = argv.pop(0)
        if a == "--exclude" and argv:
            excludes.append(argv.pop(0))
        else:
            args.append(a)
    if args == ["--due"]:
        closed = closed_since_retro()
        return print(f"{'due' if closed >= RETRO_EVERY else 'not yet'}: {closed}/{RETRO_EVERY}")
    if len(args) != 2:
        sys.exit(__doc__)
    print(report(load(args[0], args[1], excludes), *args))


if __name__ == "__main__":
    main()
