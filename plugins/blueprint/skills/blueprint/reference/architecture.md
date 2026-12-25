# Architecture

## Proposals
2-3 complete ones, comparable row by row: stack · services and repos · where data lives · hosting and
monthly cost · in favour · against · when it falls short. At least one is the simplest that could work.
Recommend one and say why.

What decides, in this order:
- **Personal project**: how fast the first version exists, whether the user knows or wants to learn the
  stack, cost near zero, and whether it still runs after six months without attention.
- **Work**: what the team already runs and knows, the fit with the current code, operation and risk. A new
  technology needs a problem the current ones cannot solve.

Check current versions, support dates and hosting prices in official docs; do not write them from memory.

## The basics
Part of the proposals, so the user never has to remind you. One line each, as **"I take for granted"**, with the choice and
why. Skip what the project does not have; turn into a question only what has a real alternative.

- **Data**: which database for which data, access library, migrations, cache.
- **API**: style (controllers or Minimal APIs, for example), documentation, versioning, mapping between domain and contract.
- **Shape of the code**: what a use case returns, where validation goes, which libraries the inner layers may use.
- **Errors**: format, languages, validation, retries and timeouts.
- **Access**: every public entrance, who gets in and how, service to service, secrets.
- **Messages**: who confirms, repeats, order, what is lost if a piece goes down.
- **Operation**: logs, traces, health checks, minimum machine.
- **Tests**: levels, and what blocks a merge.

Name also the well-known options left out and when they would be worth it.

## One piece or several
Start with one deployable, split inside into modules. An extra service must name its reason: it scales
differently, another team releases it, it needs another runtime, or its failure must stay isolated.
"Cleaner" is not a reason. Being able to split later needs clear module boundaries, not services.

## Repos
One repo unless parts have different owners, visibility or release cadence. For each: name, contents,
visibility, how it is created (official generator and its options), who depends on it.

## Folders
Write the **real tree** of each repo, two or three levels, one line per folder on what it holds, and
which folder may use which. Rules:
- By feature first, by technical kind inside, once there is more than one feature.
- The framework's own conventions win over any scheme.
- Only folders the first deliveries need. No empty layers "for later".
- Tests mirror the source.
- Name where the first feature goes, file by file: if that is awkward, the tree is wrong. A name that implies a
  choice, such as `StartSessionEndpoint.cs`, is a choice: list it in the basics.

If the `dev-workflow` plugin is installed, its `<stack>-craft` skill has the rules of each stack.

## Data and contracts
Main entities, how they relate, who owns each. Fields only when they are a decision. Each API, event or
external system: what crosses it and what happens when it fails.

## Security
Only with users, money, personal data or anything the public can write to. 3-5 lines sized to the project:
what is worth protecting, who could realistically go after it or break it by accident, what stops them, and
which risks are accepted and why. The accepted ones matter as much: they stop later tasks from adding
protection nobody needs. Accepting a risk is the user's decision.

## Changes in an existing codebase
- Today: how the affected area works, with `file:line`.
- Follow the closest existing example; departing from it is a decision for the user.
- What changes in each repo, migrations, compatibility while versions coexist, release order, way back.
