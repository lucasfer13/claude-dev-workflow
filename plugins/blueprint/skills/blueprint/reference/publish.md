# Tasks on GitHub

Only when the user asks. Show what will be created and where, and wait for a yes.

1. One milestone per delivery, one issue per detailed task. `Later` lines are not issues yet.
2. The issue body stands on its own: goal, acceptance, dependencies as issue links, and the decisions and contracts
   it needs copied from the blueprint, plus `Decide in the task`. Never just ids or "see BLUEPRINT.md".
3. A GitHub Project linked to the repo, with fields Status and Delivery, a board and a
   view of the current delivery. Milestones alone are not enough. `gh project` cannot create views: tell the user
   which to add by hand.
4. Write each issue number in its task (`- **Issue:** #12`). From then on `TASKS.md` defines the task and the issue follows it.

In a public repo, check that no text holds private or work data first.
