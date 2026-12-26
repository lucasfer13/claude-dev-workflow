---
name: blueprint
description: Plan a new project or a large change before building it — brainstorming, architecture options (stack, repos, folders, services), visual direction with a clickable prototype, one approval, then small tasks for /dev-task. Use when the user invokes /blueprint or says "quiero hacer una app", "tengo una idea", "vamos a planificar este evolutivo", "cómo encajo este funcional", "divide esto en tareas", "prepara la siguiente entrega", "retoma el blueprint", "plan this project", "how does this feature fit", or anything equivalent. Not for a change that fits in one /dev-task.
---

# Blueprint

`$ARGUMENTS`

Decide what is expensive to change later, see it working early, and leave the rest to each task.
You do all of it in this conversation: ask, propose, write. Talk and write in the user's language.

## Which path

| | **project** — something new and personal | **change** — a large change with a functional spec |
|---|---|---|
| 1 | Brainstorm | Understand the spec |
| 2 | Idea | Fit: how it enters the codebase, or a new one |
| 3 | Architecture and design together, with a prototype | Design and prototype, only if screens change |
| 4 | **One approval** | **One approval** |
| 5 | Skeleton first, then small deliveries | Tasks by repo, in order |

Infer the path from the request; ask only if it could be either. A new product at work with a spec
takes the *change* path and adds the skeleton. If the whole thing fits in one `/dev-task`, say so and
stop here.

Match the size of the answer to the project. A personal app needs a page and a good prototype, not
roles, metrics, compliance or scaling plans. Add those only when the project really has them.

## Files

`docs/blueprint/<name>/` in the project's repo (new project: its own new folder; several repos: the one
that leads, confirmed with the user):

- `BLUEPRINT.md` — idea or spec, decisions, architecture. [template](templates/BLUEPRINT.md)
- `DESIGN.md` — only if there is an interface. [template](templates/DESIGN.md)
- `prototype/` — the clickable prototype.
- `guide/` — only with several pieces that talk to each other: the visual guide, for the user to learn the system.
- `TASKS.md` — after the approval. [template](templates/TASKS.md)

The files hold the state: to resume, read them and continue at the first thing missing. Write a file
when its content is decided, not before. Drop template sections that do not apply.

New project: `git init` when the first file is written, and commit locally at the approval and at each new delivery, so
the plan has history. No remote without a yes. In an existing repo, commit only when the user asks.

## Asking

- Ask only when the answer changes the architecture, the design or the scope. Up to 4 questions at a
  time with `AskUserQuestion`, as options with pros and cons; plain text only for open brainstorming.
- What follows from an earlier answer, the spec or the code is not a question. List it as
  **"I take for granted"** so the user corrects it at a glance.
- What only affects one task is not asked now: it goes to that task's `Decide in the task`.
- Never ask twice. The user takes every decision; you recommend.

## 1. Start

**Project — brainstorm.** Before any document, offer 3-5 approaches that differ in what the thing *is*,
not in features: one smaller than the user asked, one bolder. One or two sentences each, plus what
makes it worth doing. The user picks, mixes or rejects; repeat until one clicks. Then write *Idea* with
at most 3-5 questions: who uses it, the main journey, what is left out.

**Change — understand the spec.** Read it whole and return: the rules in your own words, contradictions,
and gaps that block a decision. The scope is already decided: do not reopen it or invent features.
Then read the code it touches and brainstorm **how it fits**: 2-3 ways, such as extending a module, a new
module or a separate service, each with what it touches, its risk and its cost. Several repos to survey at once is the
one case for parallel `Explore` agents.

## 2. Architecture

Read [reference/architecture.md](reference/architecture.md). Present 2-3 complete proposals with the basics
table, let the user choose, then write the detail: repos, pieces, folder tree, data and contracts, start-up.

## 3. Design

Only with an interface. Read [reference/design.md](reference/design.md). In a new project it runs together with the
architecture, because each limits the other: references, 2-3 directions on the same screen, choice,
prototype of the main journey, and its texts checked if outsiders will read them. In an existing product, start from its current design system.

### The visual guide

The user cannot approve, now or in each task, what they do not picture. With two or more pieces that talk to each
other, or when the user asks, copy `templates/guide/` to `<folder>/guide/` and rewrite **only `data.js`**, following
its comments: the map, the main journeys and at least one that fails, states, channels and words. Skip it for a
single app and say so.

- Everyday words and one concrete example with real figures; each new term goes in `WORDS`, in one or two sentences.
- It explains the documents and never decides: what is still open is a likely question of its task. The lint and the approval do not cover it.
- Open it in the browser before showing it: the page lists broken references at the top. Give the user its full path.
- The detail of each task (`TASKS` in `data.js`) is added with the tasks of its delivery.

## 4. Approval

1. Run the lint: `python <this skill>/scripts/blueprint_lint.py <folder>`.
2. One pass of the `blueprint-reviewer` agent when any of these holds: *change* path, more than one service,
   money, permissions, personal data, or the user asks. Otherwise say it was skipped and why. Fix blockers and ask the user
   what they must decide; the rest go to `Learned` or to the task they affect. A second pass only if a fix changed a decision.
3. With nothing left to ask and the files final, show in one message: what will be built, the chosen architecture and why, repos to create, the
   prototype, the guide, risks, what is left to the tasks. **Stop and ask for approval, alone**: never
   together with another question, nor "with whatever you answer here". If the user adds something, settle it, then ask again.
4. On a clear yes: the same command with `--approve`. "Yes, but change X" is not a yes.

After it, notes go under `Learned` freely. Changing a decision means `status: draft`, the edit, and a
new approval of that change only.

## 5. Tasks

- **Skeleton first** for anything new: repo, build, one test, CI, deployment and the thinnest piece of the
  main journey working from end to end. It proves the architecture before anything is built on it.
  **One technical unknown per task**: if two technologies are new to the project or the user, the second waits for the next task.
  Creating remote repos, domains or paid services needs its own yes.
- **Deliveries**: each one leaves something the user can open and use. Slice through every layer, never
  "all the database, then all the screens".
- **Write only the next delivery's tasks**; later ones are one line each. In a *change* the user may ask for
  all of them, to estimate or share out.
- A task says what and when it is finished, not how. How is planned in its own `/dev-task`, against
  the code as it is then. Copy into `Context` the decisions it needs, so it stands on its own.
- 2-6 tasks per delivery, and **at most 5 in the first**. More means the delivery is too big: cut what the user sees first, not
  quality. Something publishable on its own, such as the web without the demo, is its own delivery. A single task holding several unrelated results gets split.

Close with: the first task, and the advice to run `/dev-task T-1` in a new session.
To put tasks on GitHub, only if asked: [reference/publish.md](reference/publish.md).

## Next delivery

When a delivery is done: ask what the user thinks after using it, read `Learned` and the finished tasks,
and compare the architecture with the real code. Adjust what turned out wrong, then write the tasks of
the next delivery. The list in `Later` is a guess and may be reordered or dropped.
