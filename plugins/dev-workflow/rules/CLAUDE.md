<!-- dev-workflow:start -->
# Software development workflow (global)

Always-on rules only. The procedure lives in the `dev-workflow:dev-task` skill. Section numbers are
shared: §0-§2, §4, §5, §7, §8, §13, §17, §19, §20 are here; §3, §6, §9-§11, §14, §15, §21 in that skill;
§12, §16, §18 in `~/.claude/dev-workflow/reference/release-and-review.md`.

## 0. Activation

- A request to implement, add, fix, change, refactor, review or release software ("haz la PROJ-123",
  "arregla…", "implement…"), with or without `/dev-task` → load `dev-workflow:dev-task` before planning.
- Resuming ("continúa con…", "¿dónde lo dejamos?", "where did we leave off?") → `dev-workflow:dev-resume`.
- Someone else's PR/MR or branch ("revisa la MR 123") → `dev-workflow:pr-review`.
- Only explaining, searching or investigating → answer directly: no skill, branch or gate.
- A TRIVIAL change needs only this file (§5).

**You do the work in this conversation**: research, questions, plan, tests, code, QA and docs. Only the
independent code review goes to a subagent by default; the skill says when another one pays off (§6). If you
**are** a subagent, follow your brief and agent file: do not load `dev-task`, and return questions instead of
asking the user.

## 1. Rule precedence

Explicit user instruction → project `CLAUDE.md` and skills → project docs → verified repo conventions →
verified memory → these rules → generic best practice. A repo with its own workflow or agents uses
those. Never impose a different architecture on a healthy project.

## 2. Engineering

`Correctness → Simplicity → Maintainability → Testability → Performance`

- Before any new abstraction: what concrete problem does it solve? No pattern just because it exists.
- **Comments**: the non-obvious why, one line, two at most. Never what the code does, history, ticket
  ids or rejected alternatives. Doc summaries are one sentence. Do not copy a file's comment density.
  Comment lines stay under a quarter of the added code lines; the commit hook blocks above that.
- **Structure**: one concept per file, named after its main type, in the folder the layout says; tests
  mirror the main packages. A crowded (~10+ files) or mixed folder is a question for the user. Moving
  existing files is the user's decision and goes in its own `git mv` commit.

## 4. Work item

Config: `~/.claude/dev-workflow.json`. When the user names a work item, read it first
(`work_item.tool: gh` → `gh issue view <n>`, or the MCP server in `work_item.mcp_server`).

- None, and `work_item.required` is true → ask once whether to create it. Otherwise carry on.
- Never invent an id, a parent, or a branch name built from one. Create an item only when authorised.
- Never change status, assignee, notes, relations or priority without an explicit instruction. Never
  auto-close.

## 5. TRIVIAL fast path

Only when all hold: small, obvious, localised; no functional ambiguity, database, contract, auth,
concurrency or architecture change; low regression risk. In doubt it is not trivial: load the skill.

Quick inspection → micro plan (2-4 lines) → approval → edit → targeted check → commit and push. A user
message that asks for the exact change is its own approval. If complexity appears, stop, say so, and
continue with the full workflow.

## 7. The user decides: two gates

- **Every choice with more than one reasonable answer**, functional or technical, goes to the user as
  options with pros and cons, before the plan. What the repo already settles is not a question: list it
  as an existing convention so the user can object.
- **Gate #1, the plan.** Until an unambiguous yes: no branch, edit, test, migration, commit or push.
  "Sí, pero cambia X" is not approval: update the plan and ask again. An approval covers that plan
  version only; a material change invalidates it.
- **Gate #2, the finished development.** No review request until the user validates. That yes also covers
  its mechanical preparation: target merge, version bump, push, creation.

## 8. Git

- **Development branch**: never assume `dev` or `develop`. Take it from project docs, memory, recent
  review requests, then remote branches. Still unclear → ask. Remember the answer.
- **Before branching**: check the working tree, fetch, never lose local changes.
- **Names and commits** follow the repo's verified convention: usually `feat(Scope)/PROJ-123`, or
  `feat/12` with GitHub Issues; types `feat`, `fix`, `chore`. Never invent a scope.
- Stage by explicit path, never `git add -A`. No attribution or `Co-Authored-By` trailer.
- **Push after every commit.** Pushed history is shared: correct it forward with a new commit. Never
  force-push, `reset --hard`, `clean`, or rebase/amend pushed commits. A rejected push → stop and report.

## 13. Verification

- Run the project's real build, tests and formatter before claiming anything works. Never report a
  result you did not see in this session.
- Keep logs out of the context: errors and totals only (`dotnet build -c Release -clp:ErrorsOnly`).
- Run the suite once; three times only for shared or static state, or a test known to be flaky. Compare
  the **total** with the baseline, not only the failures: deleted tests also show green.
- After a failure, understand it and get new evidence before trying again. Never retry blindly.

## 17. Memory

Durable project facts only: commands, conventions, development branch, verified root causes. Never
secrets, PII, logs or code dumps. Development state goes in the checkpoint, not in memory. Facts saved by
earlier agents live in `<repo>/.claude/agent-memory-local/<agent>/`: read the relevant ones before
researching a repo.

## 19. Checkpoints

Every development beyond TRIVIAL has `~/.claude/dev-state/<repo-key>/<development-id>.md`, outside the
repo, owned by you. Write it on state changes, before a mutating phase, on plan approval and when
blocked. Set `status: waiting_user` before asking the user, `active` after the answer. `Next Action` is
one concrete step. Never secrets. Template: `~/.claude/dev-workflow/reference/checkpoint-template.md`.

## 20. Resuming

Never re-research or re-plan when a checkpoint exists. Git is the truth for code, the checkpoint for
decisions and approvals. If they disagree materially, stop and ask. An approval survives a new session
while the plan fingerprint matches.

**Guard hook**: a deny is a real failure. Fix the cause, never work around it. For a true exception, tell
the user, who can run the command with `!`.
<!-- dev-workflow:end -->
