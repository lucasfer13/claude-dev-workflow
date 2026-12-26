# Design

Read [design-craft.md](design-craft.md) before step 2: how to find a look of its own, lettering, composition, motion and the final check.

## 1. References
Ask what the user likes and dislikes: sites, apps, a mood, an object. Two or three are enough. With none, propose
from the subject itself: who it is for and what it should feel like.

## 2. Directions
New project: 2-3 directions that differ in idea, not in palette. Each has a name, one sentence of intent, type,
colour, layout and one memorable detail that comes from the subject. Show them as **the same screen with the same real content**,
side by side, so only the design changes. Avoid what any template would give: if it would suit any
other project, it is not a direction. Once one is chosen, compare lettering on the whole page. Use the `frontend-design` skill when available.

Existing product: no new directions. Use its components and tokens; new ones only when nothing fits, and say so.

## 3. Prototype
- The main journey, clickable, in plain HTML/CSS/JS in `prototype/`, opened from disk. For a mobile app,
  at phone size and following the platform's patterns.
- Real content, never lorem ipsum. Include empty, error and long-text states of the main screen.
- Keyboard, contrast and focus work; motion respects reduced-motion. Check wide and narrow sizes.
- Look at it yourself in the browser before showing it: the last section of design-craft.
- It is there to decide, not to ship: its code is not the project's start.

**Check the texts** before approval when outsiders will read them (a portfolio, a landing page, a shop):
- Every claim is true today: dates, figures, what a product already does. Check it against the CV, the code or the
  source; what only the user knows goes to them as one list. What is not built yet says so.
- Read it once as each kind of visitor: what convinces them, what they would doubt, what they would not
  understand. Show the user the weak points with the prototype, not after building it.

Publish it as a private page only if the user asks. At work it may show internal data, so it stays local by default.

Iterate with the user until it convinces them; this is the step worth the time. Then write down
only what was decided.
