# Design craft

Read before drawing directions or building the prototype. The user's words and an existing design system win over
anything here.

## Find a look that belongs to the subject
1. Say in one sentence what only this project does, who looks at it and where.
2. Name the page everyone makes for this kind of project, and its obvious opposite. Neither is a direction.
3. List 6-7 concrete things from the subject's world: signs, printed matter, tools, places, rituals, notations. For
   each: its colours, its lettering, its one recognisable trait. Several of the same family count as one; dig further.
4. Build each direction from a different one. Take its **system** (palette, lettering, order, density), not a costume: the page still
   works as a page, links look like links, and nobody has to get the reference.
5. Swap test: with another name and logo, would it suit any other project? Then it is not finished.

## Lettering
The quickest way to look generic, so decide it by looking, not by name.
- Discard the first two or three typefaces that come to mind, and those seen on every generated page: Inter, Geist, Space Grotesk,
  Bricolage Grotesque, Playfair, Instrument Serif, Fraunces.
- Try 8-12 candidates **with the real headline**, in the project's language (accents, ñ, ¿, numbers), and keep 3 that differ in idea.
  Show them on the whole page with a switch.
- The display face has character; the body face is quiet and reads well. A second family needs a job of its own.
- Body 16px or more, 45-75 characters per line. Headings balanced, letters never touching. Tabular figures where numbers change.
- Check licence and weights, and serve the files from the project.

## Composition
- One bold thing per page, taken all the way; everything around it goes quiet. If everything shouts, nothing does.
- Open with what only this project can show, ideally working: something to try beats a sentence about it.
- Skeleton test: remove the words. Do size, order and space still say what matters?
- Vary the rhythm between sections. The same list or grid three times in a row reads as filler.

**Leave out unless there is a reason from this project:** rows of equal cards with an icon · small label above each heading ·
01/02/03 without a real sequence · big number with a caption · gradient text · decorative glass or glow · coloured bar
on one side of a card · monospace to look technical · emoji as icons · offset frame around a photo · the same fade-in on every section.

## Motion
Ask in this order, and drop it at the first "no":
1. **How often is it seen?** Many times a day or from the keyboard: none. Now and then: short. First time or a success: room to delight.
2. **What does it do?** Answer the user, show where something comes from, show a change of state, soften a jump, or explain. "It looks good" is not a reason.
3. **Is it quick?** Press 100-160 ms, menus 150-250, panels 200-500; only explanations may take longer.

- Entering or leaving: strong ease-out, `cubic-bezier(.23,1,.32,1)`. Moving on screen: ease-in-out. Never ease-in.
- Buttons respond to the press (`scale(.97)`). Nothing appears from `scale(0)`: start at .95 with opacity. Menus grow from
  their button; dialogs from the centre.
- Animate `transform`, `opacity` and `clip-path`; name the properties, never `all`. It must be interruptible.
- `prefers-reduced-motion` gets the final state at once.

## Look at it before showing it
Take screenshots at phone, laptop and wide sizes, and answer from what you see:
- In three seconds: what is it, and what can I do here?
- Text contrast 4.5:1 (3:1 if large), nothing cut, touching or overflowing, longest real text included.
- Hover, press, focus, loading, empty and error exist where they apply. The main action works by keyboard.
- At most four choices at a time, and everything needed to decide is on the same screen.
- What is the weakest part of the page? Fix that one. Then remove one thing.

## Sources
Distilled in our own words from [Impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0, Paul Bakaus) and
[Emil Kowalski's skills](https://github.com/emilkowalski/skills) (MIT, © 2026 Emil Kowalski). None of their programs or hooks are used.
