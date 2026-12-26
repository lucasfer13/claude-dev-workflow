---
kind: project            # project | change
ui: true                 # false: no DESIGN.md
status: draft            # approved is written by blueprint_lint.py --approve
approved_hash: null
---
# <fill: name>

## Idea
<fill: what it is, for whom, why it is worth doing. Half a page at most.>

**Main journey:** <fill: 3-6 steps, from opening it to getting what they came for>
**Left out:** <fill>
**Taken for granted:** <fill>

## Spec
<fill: change only, instead of Idea. Rules in short, link to the original, gaps and how each was settled.>

## Today
<fill: change only. How the affected area works, with file:line.>

## Proposals
| | A · <fill> | B · <fill> |
|---|---|---|
| Stack | | |
| Services and repos | | |
| Data and hosting | | |
| In favour | | |
| Against | | |
| Falls short when | | |

**Chosen:** <fill: which and why>

## Repos
| Repo | Contains | Visibility | Created with |
|---|---|---|---|

## Pieces
<fill: modules or services, what each does, how they talk. A diagram if it helps. Each extra service says why it exists.>

## Basics
| Topic | Chosen | Why |
|---|---|---|
| <fill: data, API, errors, access, messages, operation, tests: only those that apply> | | |

## Folders
```
<fill: real tree, one line per folder>
```
**Who may use whom:** <fill>
**First feature goes in:** <fill: file by file>

## Data and contracts
<fill: entities and relations; APIs, events and external systems, and what happens when they fail>

## Security
<fill: only with users, money, personal data or public write access; otherwise delete. 3-5 lines: what is protected, from whom, how, and which risk is accepted.>

## Start-up
<fill: run it, tests, CI, deployment, cost>

## Release
<fill: change only. Migrations, compatibility, order between repos, way back.>

## Decisions
| Decision | Chosen | Discarded | Why |
|---|---|---|---|

## Risks
<fill: what could sink it, and what is tried first to find out>

## Learned
