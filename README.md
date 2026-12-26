# claude-dev-workflow

A Claude Code plugin marketplace. Its main plugin, **`dev-workflow`**, is an evidence-gated development
workflow: one conversation does the work, an independent reviewer checks it, and **you take every decision**.

```
request → classify → research → questions (options, no decisions) → you decide → plan → GATE #1
→ branch → RED → GREEN → refactor → QA → docs → independent review → GATE #2 → version → PR / MR → close
```

- **One context by default.** The main conversation researches, plans, implements and documents. Other
  subagents run only for independent parallel slices, large surveys, a stuck bug, or on request.
- **Stack skills** (.NET, React, Android, Node) load only when the code needs them.
- **TDD**: test → red → implement → green; 3-8 tests per slice, only where they earn it.
- **QA on the running app**, any stack: starts the service or frontend, tests the acceptance criteria and
  leaves E2E tests in the project's own harness. How to run and try each project is kept in its own `verify` skill, so
  the next task does not work it out again. High-risk changes get an independent QA agent.
- **Per-phase acceptance criteria** (`rules/reference/transitions.md`): a phase closes only with evidence
  seen in the session. Reports are printed at the two gates, at closure and on a ✘, not at every phase.
- **You understand before you decide**: complex tasks start with a short plain-words explanation of what changes, with an
  example, before any question.
- **Two human gates**: plan approval and final validation before the review request.
- **Checkpoints** in `~/.claude/dev-state/` so any session can resume a development (`/dev-resume`), plus
  an append-only trace, rendered to a private page only when you ask.
- **Guard hook** (PreToolUse) enforcing what text rules keep missing: no force-push / `reset --hard` /
  rebase of pushed history, no attribution trailers, no work-item ids or comment bloat (> ¼) in commits,
  review-request title and sections, filler openers and over-long sections, ASCII-only tracker writes, forbidden models, no repo edits before
  the plan is approved.

## Install

```
/plugin marketplace add lucasfer13/claude-dev-workflow
/plugin install dev-workflow@lucasfer13
```

Then, in a new session, run **`/install-rules`**. A plugin cannot ship a `CLAUDE.md`, so this skill:

- writes the rules between `<!-- dev-workflow:start -->` and `<!-- dev-workflow:end -->` in
  `~/.claude/CLAUDE.md` (backup first; the rest of the file is untouched);
- copies the reference docs and scripts to `~/.claude/dev-workflow/`;
- creates `~/.claude/dev-workflow.json` from the example if you have none.

Re-run it after every plugin update. Requires Python 3 on `PATH` (for the guard and the trace renderer).

## Configure — `~/.claude/dev-workflow.json`

```json
{
  "work_item": { "prefix": "PROJ", "tool": null, "required": false, "mcp_server": null, "ascii_only": false },
  "review_request": { "tool": "gh", "mcp_server": null, "title_format": "{id} - {subject}",
                      "sections": ["Summary", "QA", "Tests"] },
  "versioning": "semver",
  "forbidden_models": []
}
```

| Key | Meaning |
|---|---|
| `work_item.prefix` | Ticket id prefix (`PROJ` → `PROJ-123`); `null` for none. Also what the guard strips from comments. |
| `work_item.tool` | `gh` for GitHub Issues (use prefix `#`; PRs get `Closes #12`), `mcp` for an MCP tracker, `null` for none. |
| `work_item.required` | Ask for a work item before starting a development. |
| `work_item.mcp_server` / `ascii_only` | MCP server of your issue tracker, and whether its writes must be ASCII. |
| `review_request.tool` | `gh` (GitHub PR), `glab` (GitLab MR) or `mcp` with `mcp_server`. |
| `review_request.title_format` / `sections` | Enforced by the guard on create/edit. |
| `review_request.max_section_words` / `banned_phrases` | Filler guard on every review-request body, release PRs included: words per section (positive integer; absent or invalid = 200) and phrases denied at the start of a line outside code fences (`[]` disables them). |
| `versioning` | `semver`, or `revision` (4-part; only REVISION moves into the dev branch). |
| `forbidden_models` | Models the guard refuses for subagents. |

## What's inside

| Path | |
|---|---|
| `agents/` | `code-reviewer` (default), plus optional qa-engineer, architects, implementers, test-engineer, debugger, mr-reviewer (for `/pr-review`), codebase-researcher, documentation-release-maintainer, issue-tracker-coordinator, review-request-publisher — invoked as `dev-workflow:<name>` |
| `skills/dev-task` | the procedure: runs a development through the workflow (also triggered by "implement…", "fix…") |
| `skills/*-craft` | design and implementation rules per stack: `dotnet`, `react`, `android`, `node` |
| `skills/dev-resume` | resumes a development from its checkpoint, reconciled against git |
| `skills/pr-review` | quick read-only review of someone else's PR/MR or branch: quality, AI slop, edge cases (`--deep` for opus) |
| `skills/agent-retro` | retro over the traces, offered every 5 closed developments: lessons noted at each closure, metrics per phase and at most 3 change proposals the user approves |
| `skills/install-rules` | installs / updates the rules |
| `hooks/` | the guard |
| `rules/` | short always-on `CLAUDE.md` rules, reference docs, trace renderer |

A project-level `CLAUDE.md` or project skills always win over these rules.

## Plugin 2 — `blueprint`

For before the code: a new project, or a change too large for one `/dev-task`. One command, `/blueprint`,
with two paths:

| | New project | Large change with a functional spec |
|---|---|---|
| 1 | Brainstorm 3-5 different approaches | Understand the spec, find gaps |
| 2 | Idea in half a page | 2-3 ways to fit it in the codebase or a new one |
| 3 | Architecture and design together, with a clickable prototype | Design and prototype, only if screens change |
| 4 | **One approval** | **One approval** |
| 5 | Skeleton working end to end, then small deliveries | Tasks by repo, in order |

- **Architecture** compares complete proposals (stack, services, repos, hosting) and ends in the real
  folder tree. An extra service has to justify itself.
- **Design** compares visual directions on the same screen before prototyping the main journey, with a short craft guide
  (lettering, composition, motion, final check) distilled from [Impeccable](https://github.com/pbakaus/impeccable) and
  [Emil Kowalski's skills](https://github.com/emilkowalski/skills).
- **Visual guide**, when several pieces talk to each other: a page with the map, step-by-step journeys (also the ones that
  fail), what each task adds and a glossary. `/dev-task` uses it to explain each task and keeps it up to date.
- **Tasks** are detailed one delivery at a time and say what, not how; `/dev-task T-1` plans the how.
- **Few questions**: only those that change architecture, design or scope. The rest is listed as taken for granted.
- **Files** in `docs/blueprint/<name>/`: `BLUEPRINT.md`, `DESIGN.md`, `prototype/`, `guide/`, `TASKS.md`. A small lint checks them
  and a hook keeps approved content from changing unnoticed.
- One independent review before the approval of a large change, or of anything with several services, money, permissions or personal data.

```
/plugin install blueprint@lucasfer13
```

**Coming from 0.2**: the phase commands (`/blueprint-scope`, `-tech`, `-design`, `-backlog`, `-review`, `-change`),
the online doc and the dashboard are gone, and documents have another format. Finish an open blueprint with 0.2 before updating.
`/dev-task` still runs its tasks.

## Development

```
python tests/test_guard.py     # guard cases against a throwaway repo
python tests/test_blueprint.py # blueprint lint and hooks
python tests/test_agent_retro.py # trace metrics of agent-retro
scripts/leak-check.sh          # run before every push
```

## License

MIT
