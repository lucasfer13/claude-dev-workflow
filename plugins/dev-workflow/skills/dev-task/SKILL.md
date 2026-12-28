---
name: dev-task
description: >-
  Run a software development task end to end in the main conversation: work item, classification,
  research, questions to the user, an approval gate on the plan, TDD RED to GREEN, QA on the running
  app, documentation, an independent code review and a second approval gate before the review request (PR/MR). Use when the
  user invokes /dev-task, and equally whenever they say "haz la PROJ-123", "implementa…", "añade…",
  "arregla…", "corrige este bug…", "modifica…", "cambia…", "refactoriza…", "crea un endpoint…",
  "necesito…", "revisa esta rama", "prepara la release", or the English equivalents "implement…",
  "add…", "fix…", "change…", "refactor…", "create an endpoint…" or "I need…". Works for .NET, React,
  Android, Node and other stacks; the stack is detected, never assumed.
---

# /dev-task

`$ARGUMENTS` is the task: a work item (`PROJ-123`), a sentence or a bug report. The always-on rules
(decisions, gates, git, verification, checkpoints) are in the `dev-workflow` section of
`~/.claude/CLAUDE.md`; this skill is the procedure. A project's own workflow or skills outrank both.

You do the work yourself, in one context: whoever reads the code also plans it, writes it, tries it and
documents it. The one default subagent is the reviewer, because it has not seen your reasoning.

```
work item → classify → research → QUESTIONS → plan → GATE #1
→ branch → RED → GREEN → refactor → QA → docs → independent review → GATE #2 → version → PR / MR → close
```

## 3. Classify

`READ_ONLY | TRIVIAL | STANDARD | COMPLEX | BUG | DOCUMENTATION_ONLY | RELEASE_PREPARATION | CODE_REVIEW`,
from the request and a quick inspection. In doubt → STANDARD.

- **READ_ONLY**: answer. No branch, no gate.
- **TRIVIAL**: global §5.
- **DOCUMENTATION_ONLY**: micro plan → approval → edit → targeted check. No reviewer.
- **CODE_REVIEW**: `code-reviewer`, read-only, until the user asks for fixes.
- **RELEASE_PREPARATION**: `~/.claude/dev-workflow/reference/release-and-review.md` §12.
- **BUG**: §10. **STANDARD / COMPLEX**: §6.

**`--evaluate`** (`/dev-task <id> --evaluate`): an evaluation, not a development. Classify `READ_ONLY` and
write the checkpoint with `verdict` (`defect` | `not_code`), `verdict_reason` and `verdict_at`. One
checkpoint per work item and repo: an existing development checkpoint is opened, never duplicated;
re-evaluating rewrites `verdict*`. A later `/dev-task <id>` without the flag reclassifies that same file
(`status: active`, new `task_class`, `verdict*` kept).

## 6. STANDARD / COMPLEX

1. **Start.** Read the work item (global §4). Check that the target branch does not already contain the
   work. Create the checkpoint; with no work item its id is `local-YYYYMMDD-HHmm-<slug>`.
2. **Load the stack skill** for what the code really uses: `dev-workflow:dotnet-craft`, `react-craft`,
   `android-craft` or `node-craft`. Only the relevant ones; none for another stack.
3. **Research.** Find the seam, the closest analogue, the affected tests and the folder layout. Stop
   when you can name the choices and the files. Never repeat a search. Everything read here stays in the
   context until the end, so **read only what the task touches**: first the file list and `grep`, then whole
   files only on the path of the change and its closest analogue. The rest of the repo by signature or excerpt,
   and long command output or library source filtered to the lines that answer the question.
4. **Explain, then ask.** Before the first question of a COMPLEX or blueprint task, orient the user in under 15
   lines of plain words: which pieces it touches, what happens today and what will happen, one example with real
   data, and each new concept in a sentence. No file names, no plan yet. With a blueprint guide, take it from there
   and give the full path to open it. Each question still stands on its own: that text may be out of sight.
   Ask with `AskUserQuestion`: each open choice as options with pros and cons, and
   `file:line` context. Nothing pre-selected; a one-line hint is fine. List the conventions you follow
   without asking. An answer that rejects the premise means reframing the question, not forcing an
   option. Never re-ask a settled one.
   **No precedent in the repo** (new repo, first API, first screen) → the shape of the code is open too: go
   through the stack skill's "Decisions to check". What its defaults or the user's memory settle is shown in
   the plan; the rest is a question.
5. **Plan.** Sections that apply: Goal · Current behavior · Proposed solution · API contract ·
   Persistence · Validation / Business Rules · Error Handling · Tests · QA (acceptance criteria and how to
   start the app, or why it does not apply) · Documentation · Files ·
   Risks / Preconditions · Out of Scope. Record the user's answers verbatim. Name exact files and
   signatures, never method bodies. Under 150 lines; up to 300 for several areas or no precedent. Beyond
   that it is two tasks. What the plan says about an external service or tool (limits, defaults, what it does on
   its own, cost) is checked in its docs or by trying it; otherwise it goes under Risks as "not verified".
   Material the user still owes (files, keys, a confirmation) names the step it blocks: usually the
   release, not the merge. Save it as `<id>.plan.md` next to the checkpoint, with its fingerprint. It must be
   enough for a clean session to implement: the traps found in the research go in it, and `Files` marks the
   ones to **read first**, 15 at most. End it with one line, `Implementation: <who> because <why>`:
   - **New session, same model**: the default for COMPLEX, and for any task whose research was long. The plan
     keeps the conclusions, and the code starts with a clean context.
   - **Here**: STANDARD work after a short research.
   - **New session on Sonnet**: long, mechanical work with a clear analogue in the repo.
   - **Parallel implementers**: independent slices or repos (below).
6. **Gate #1** (global §7). Show the plan and stop: "¿Apruebas este plan para empezar el desarrollo?" With no
   precedent, the message itself, not only the file, has a short "How the code will look": folder tree, entry
   point style, what a use case returns, where validation goes, with real file names. End with the answers the user
   can give, the recommended `Implementation` first, as text and not in a dialog, which could hide the plan:
   - «apruebo»: approved, and the code goes in a new session (or here, whichever the plan recommends).
   - «apruebo, sigue aquí» (or «en sesión nueva»): approved, with the other option.
   - Anything else is a change: update the plan and ask again.

   **Do not mention `/clear` before the yes**: a session cleared too early loses the approval and shows the plan twice.
   After the yes, add to the plan or checkpoint what the user clarified in the conversation, record the
   approval with `status: active` and one concrete `Next Action`, and only then, for a new session, stop with
   the two steps: `/clear` (or `claude --model sonnet`), then "continúa con la PROJ-123". Never
   switch model mid-session: it discards the prompt cache.
7. **Branch, implement, QA, document** (§9), then **review** (§15) and **gate #2** (§14).
8. **Review request.** Read `release-and-review.md` §12 and §16, bump the version if it is manual, verify
   quickly, push and create it yourself. Write the body to `<id>.pr.md` next to the checkpoint and check it before
   publishing: `python "<this skill's directory>/../../hooks/guard.py" --check-body <file>` counts the words of each
   section. Then publish in a separate command, with the literal absolute path: the guard reads the file before the
   command runs, so it cannot resolve `$VAR` or a file written in that same command. Then write the lessons (below §21) and close the checkpoint.

### Optional: `/goal` between the gates

Between gate #1 and gate #2 the work can run without stopping. When the plan is long, offer the user this
line to type once it is approved; never set it yourself, and never use it for questions or the plan:

```
/goal Plan <id> implemented; build and full suite green with totals shown; every acceptance
criterion tried on the running app or QA not applicable; review with no CRITICAL or IMPORTANT open. Also stop if I must decide something, or after 30 turns.
```

Its evaluator only reads the conversation, so show the real totals and results there. Gates, attempt limits
and `PLAN_DEVIATION_REQUIRED` still apply. `/loop` is for polling, such as CI or an open PR, not for this.

### When another subagent pays off

Delegate work that needs little context from this conversation and returns a compact result:

- **Independent slices in parallel**, with separate files or repos and a settled contract, such as a .NET
  API and a React client: one `*-implementer` per slice, after gate #1.
- **A large survey** whose output you will not need again: many unfamiliar files, another repo →
  `codebase-researcher` or `Explore`.
- **Fresh eyes** on a bug where three hypotheses have failed → `debugger`.
- **High-risk QA** (§9) → `qa-engineer`.
- **The user asks** for a specific agent.

Everything else stays here, including one slice after another and the plan, code and docs of the same
change. `*-architect`, `test-engineer`, `documentation-release-maintainer`, `issue-tracker-coordinator`
and `review-request-publisher` run only when the user asks or one of these cases fits.

Briefs stay under 300 words: plan path, tasks, decisions not in the plan, repo constraints. An
implementer needs `PLAN_STATUS: APPROVED` and the plan path. Subagents never ask the user: they return
questions to you. Never two agents on the same files, and never parallel version bumps or branch
operations. Check their numbers yourself.

## 9. Implement: TDD

`RED → GREEN → REFACTOR`, tests before behaviour, for STANDARD, COMPLEX and BUG.

- **RED**: run the test and see it fail for the right reason: missing behaviour, wrong result, or a
  planned member that does not exist yet. A broken fixture, path, restore or syntax is not a RED.
- **GREEN**: the plan, implemented with the least accidental complexity. Then run the relevant suite.
- **REFACTOR** only for a concrete gain, tests still green, no wider scope.
- **Few tests**: core behaviour, edge cases that can really happen, one regression per bug, contracts a
  client reads. Normally 3-8 per slice. None for mappings, field copies, getters, framework behaviour,
  or an assertion on a stub the test itself set up. Parameterise instead of repeating.
- **Prove that they protect**, before the review: break each key behaviour once (drop a field, change an order, skip
  a branch) and see a test fail; undo it. Try inputs with the empty or absent value and with the longest real one.
- **Every wait in a test has a limit**, so a missing answer fails that test and does not hang the suite.
- **`TDD_EXCEPTION`**, with one line of why: docs, generated code, visual-only changes, config with no
  harness, or disproportionate test infrastructure.
- **Missing material never leaves the main branch red**: a known failure hides the next one. Put that check
  where it blocks, such as the deploy job, and keep the suite green. Prove that it blocks.
- **No surplus code**: no parameter, wrapper, interface or option without a caller, no helper that
  already exists (grep first), no handling for cases that cannot happen here.

**Then QA on the running product**, when the change alters behaviour visible from outside: a screen, an
endpoint, a message, a job. Skip it, with the reason, for docs, config, internal refactors or a library
with nothing to start.

- **Start from the project's recipe**, `.claude/skills/verify/SKILL.md`, if it exists; it says how to run and
  try this product. After QA, correct what was wrong or missing in it.
- Start the affected service or frontend and exercise **every acceptance criterion of the approved plan**,
  plus the edge cases that can really happen and the closest existing flow. Judge against the criterion,
  not against what the code does, and show what you observed: response, screen, log, side effect.
- Fix what fails here, with a regression test at the lowest level that catches it, then try it again.
- **Leave E2E tests** for what you proved: normally 1-4, deterministic, in the project's own harness. No
  harness → propose one; a new dependency is the user's decision.
- **No recipe yet** → write it from what you just ran, in the same branch, and list it in the plan's Files so
  the user can say no (in a shared repo the team sees it). Under 60 lines, frontmatter `name: verify` and a
  `description` of when to use it: start and stop commands and how to know it is ready · main journeys, step
  by step, with the expected result · test data and accounts, never secrets · E2E command · known traps. Only
  commands seen working. This task's own scenarios stay out unless they are a main journey.
- Local or test environments only, never production. Stop the processes you started, remove your data.
- **Delegate it to `qa-engineer`** instead (or the project's own QA agent) only for payments, permissions,
  possible data loss, flows across several services, or when the user asks. Brief: criteria, start command,
  branch, allowed environment; not your reasoning. Read and run the E2E tests it leaves, then commit them.
  Fixes are yours; it re-tests only what they affect, at most twice. `BLOCKED` is never a pass.

**Then document your own change**, before the review: remove temporary comments, fix API docs (OpenAPI is
the source, not the viewer), follow the repo's real CHANGELOG convention, and grep the repo for docs that
still describe the old behaviour. Check that the diff has no work-item ids in comments.

## 10. Bugs

`Symptom → Evidence → Hypothesis → Verification → Root cause`, then questions, fix plan, gate #1,
regression test first, fix. Reproduce it or say why you cannot. After three hypotheses without new
evidence, stop guessing: get new evidence or bring in `debugger`. For library questions: installed
version → its real code → official docs → official issues → other sources.

## 11. Deviations

Naming, imports, compile fixes and other details compatible with the plan are yours. **Stop** with
`PLAN_DEVIATION_REQUIRED` when the code needs an unplanned migration, contract, dependency, service,
storage or architecture change, noticeably more scope, or an open choice that neither plan nor repo
settles. Say what the plan assumed and what the code requires, give options, update the plan and go
through gate #1 again.

A smaller difference in behaviour, even a clear improvement, does not stop the work: correct the plan and
name it at gate #2 under `Differences from the plan`.

## 14. Gate #2 report

Real data only, then stop: "¿Validas el desarrollo y quieres que prepare/publique la PR?"

```
Development ready
Work item · Branch → Target
Changes: …
Differences from the plan: … or none
TDD: RED … / GREEN …
Validation: build · tests (total vs baseline) · format · CI
Documentation: …
Review: open findings, or none
QA: scenarios passed / total · E2E tests added · not tested, or why it did not apply
Look here: 2-4 file:line anchors, riskiest or unreviewed first
Risks / Preconditions / Not verified: …
```

**A CI that has never run is not evidence.** When this change creates or edits it, make it run on pushes to the
working branch and see it finish before this report. If it cannot run yet, say so under `Not verified`.

## 15. Independent review

- Run `dev-workflow:code-reviewer` once, on finished work, when the diff changes code, tests, project
  files or manifests. Skip it for a diff with only docs, comments or markdown.
- **Use a model that did not write most of the diff**: you on Opus → pass `model: sonnet`; you on Sonnet
  → `model: opus`. Never one listed in config `forbidden_models`.
- Brief: diff range, plan path, what is already verified, and the QA evidence per criterion. Not your
  reasoning. Ask it to check that each criterion has real evidence and that no E2E test locks in a bug.
- If the diff touches PII, auth, credentials or an external integration, also run the project's security
  reviewer when it has one; otherwise ask this reviewer to cover it explicitly.
- Fix CRITICAL and IMPORTANT findings yourself, with a regression test when useful. Each finding ends
  fixed, deferred or rejected with a reason. Re-review only the fix diff, only after a blocking
  finding, at most twice; then show the user what is still open.
- **Changes after the review**, including what the user asks for at gate #2: if they touch what the first rule
  of this section covers, the reviewer reads only that diff before the merge. This is not one of the two re-reviews.
  **Batch them**: while the user still has doubts or changes, answer and implement, but do not launch a review
  per change. Ask whether anything else is coming, then send one review with the whole diff. Same if doubts
  arrive before the first review.
- If a review fix changes behaviour, run the affected E2E tests and scenarios again.

## 21. Acceptance criteria and trace

Every phase has criteria in `~/.claude/dev-workflow/reference/transitions.md`; read the section of the
phase you are closing. ✔ only with evidence seen in this session. "Not applicable" needs a reason. A ✘
gets two attempts inside its phase, then stop and show it.

**Report only at four points**: gate #1, gate #2, closure, and a stop on a ✘. Between them keep working:
one line in the checkpoint's `## Transitions` per phase, no printed block. On approval of the plan, append
only the header `## <time> · PLAN → APPROVED` to the trace: it dates gate #1 for `/agent-retro`.

At a report point, print one block covering every phase since the previous one, append it to
`<id>.trace.md` under `## <YYYY-MM-DD HH:mm> · FROM → TO`. Publish the trace as a page
(`checkpoint-schema.md` §9) only when the user asks for it:

```
▶ APPROVED → READY · PROJ-123
Phases: BRANCH · RED · GREEN · QA · DOCUMENTED · REVIEWED
Done: …
Criteria: 3-8 lines, ✔ ✘ ⚠ – with the evidence
Findings: n CRITICAL · n IMPORTANT        ← once reviewed, as first reported
Fix loops: n                              ← review rounds after the first
Attempts: QA ✘ <what failed>; GREEN ✘ …   ← failures already solved, by phase; omit if none
Review: commands and shas only
Next: …
```

### Lessons, at closure

Before the closure block, look back at this development and keep **0 to 3 lessons**. Each one starts from a
fact, never from an opinion about your own work: the user corrected you or changed something already built, the
reviewer or QA found it, or work was done twice. None is a normal result; do not fill the quota.

| The lesson is | It goes to |
|---|---|
| A project fact or technical trap | Project memory (global §17) or the `verify` recipe, now |
| A preference of the user | One question at the end: save it, and for this project or for all? All → their own `~/.claude/CLAUDE.md`, outside the dev-workflow block |
| A failure of the workflow | Only the trace. Never change a rule, skill or hook because of one case |

Add one line per workflow failure to the closure block, or `Lesson: none`. It says what happened and what would
have caught it earlier, with no secrets or personal data:

```
Lesson: late-decision · four code style choices changed after coding · show them at gate #1
```

Causes: `late-decision` · `wrong-assumption` · `weak-test` · `missed-check` · `rework` · `environment` · `other`.
Subagents write none: what they found enters here.

Then run `python "<this skill's directory>/../agent-retro/scripts/trace_metrics.py" --due`. If it prints `due`,
end the closure message by offering `/agent-retro`; never start it yourself.

## Blueprint tasks

`$ARGUMENTS` is a blueprint task id (`T-3`) or the user names one → find it in
`docs/blueprint/*/TASKS.md`; several matches → ask which.

- The task is the requirement, not the plan. Research the code as it is now, ask what
  `Decide in the task` leaves open, and get the plan approved at gate #1 as always.
- Read `BLUEPRINT.md` and `DESIGN.md` only for what the task cites. Their decisions are taken: contradicting
  one is a question for the user.
- A dependency that is not `done` → say so before starting. An empty repo is normal for the skeleton task.
- `Acceptance` lines join the criteria of QA and gate #2. A `Security` section goes into the reviewer's brief.
- **`guide/` exists** → use it to explain the task (§6, step 4). At closure, with the status change, add the task to its
  done list and correct what turned out different in the map, the journeys or the words; nothing else. Open it once to
  see that it reports no broken reference. No guide and several pieces → offer it once, do not create it.
- Set `Status` to `doing` on start and `done` when its review request is merged, or when the user
  accepts it if there is none. What contradicted the blueprint goes as one line under its `Learned`.
- The user approved something that changes the blueprint's body, such as its folders → edit it with
  `status: draft`, show that change and ask for its approval at gate #2, then run the blueprint lint with
  `--approve`. Never leave it `approved` with a hash that no longer matches.
- Last task of the delivery → suggest `/blueprint` to prepare the next one.
- Older blueprints keep tasks (`T-03.2.1`) in `BACKLOG.md`: the context pack is the requirement and progress
  goes to `PROGRESS.md`.
