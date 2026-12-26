---
name: agent-retro
description: >-
  Retro of the agent workflow from the dev-state traces: lessons noted at each closure, metrics per phase (✘,
  review loops, findings, plan changes, time between gates), reasons grouped by cause, and at most 3 change
  proposals with evidence — rules to add, rules to drop, pre-flight checks, trace format — that the
  user approves one by one. Use when the user invokes /agent-retro, or says "run the agent retro",
  "workflow metrics", "what keeps failing in our developments", "haz la retro de los agentes".
  Never changes rules, agents or hooks without approval.
---

# /agent-retro

`$ARGUMENTS` is an optional range (`november`, `2026-11-01..2026-11-30`, `last month`). Without one:
from the last saved retro to today; with none saved, the last 30 days.

Golden rule: **the retro proposes, the user decides.** Agents never read these metrics or their
results; they only get the rules the user approves (agents that know ✘ are counted stop writing them).

`/dev-task` offers it after 5 closed developments with lessons noted; the user can run it at any time.

## Step 1 — metrics

```bash
python "<this skill's directory>/scripts/trace_metrics.py" <from> <to> [--exclude <glob>]... > ~/.claude/dev-state/_retro/last-run.md
```

Read `last-run.md`. `--exclude` skips personal or throwaway traces by `<repo-key>/<id>` or repo key;
blueprint traces are always skipped. If `UNCLASSIFIED` lists new phase names that repeat, add their
pattern to `BUCKETS` (with a case in `tests/test_agent_retro.py`) before going on; one-offs stay there.

## Step 2 — compare and group

- Compare with the previous retro in `~/.claude/dev-state/_retro/`: which metric moved after the
  changes approved then. No previous retro → say so.
- Start from the **lessons**: they hold what no ✘ shows, such as the user changing a decision after the code was
  written. The script already groups them by cause; read what is under `other` and join those that repeat.
- Group the **✘ reasons** by cause, not by phase, and join each with the lesson about the same event: environment and permissions (VPN, 403, permission
  classifier, MCP down, missing dev config), decision surfaced late, bug the reviewer caught, QA
  blocked, incomplete plan. Read a whole trace only when its line is not enough.
- A pattern needs **3 or more cases in different developments**. Fewer is an anecdote: cited, no
  proposal.
- CRITICAL/IMPORTANT counts are a floor until every review block carries `Findings: n CRITICAL · n IMPORTANT`.

## Step 3 — proposals (at most 3)

Each one:

```
P1 · <what to change, one line>
Evidence: <n> cases — PROJ-12, PROJ-31, PROJ-40 (quote the ✘ line)
Where: <exact file: ~/.claude/CLAUDE.md §x, an agent file, the guard, a skill>
Cost: <tokens per session it adds or removes>
Alternative: <the cheapest option, doing nothing included>
```

Kinds, in this order of preference:
1. **Drop or merge** a rule that prevented nothing and was not missed in the range.
2. **Automate** what a text rule does not achieve (a guard check, an architecture test in the repo,
   a pre-flight script). A hook beats a sentence.
3. **Pre-flight check** before a phase (e.g. remote reachable and work item started before the branch).
4. **New rule**, only if 1-3 do not fit, in the narrowest place that covers it (agent memory or a
   project skill before the global `CLAUDE.md`).

A trace-format change counts as a proposal when it blocks a metric that is needed.

Show the key metrics (5-8 lines), the patterns and the proposals, and **STOP**: ask which to apply
(multi-select). "Yes, but X" → redo that proposal and ask again.

## Step 4 — apply what was approved

- Only the chosen proposals, each as the smallest change in the file it names. A change inside a
  project repo (a test, the repo's `CLAUDE.md`) is not made here: propose it as a work item (§4).
- A new rule keeps the `CLAUDE.md` density: one or two lines, no history, no examples.

## Step 5 — save

`~/.claude/dev-state/_retro/YYYY-MM-DD.md`, also when nothing was approved, because it restarts the count: key metrics,
patterns with their work items, each proposal with its decision (approved / dropped and why), and
what to look at next time to tell whether it worked.

## Limits

- Never edit rules, agents, hooks or skills without explicit approval of that proposal.
- Never copy secrets, tokens or personal data found in a trace into the retro.
- Never put the metrics in another agent's context or prompt.
