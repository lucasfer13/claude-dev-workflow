---
name: react-craft
description: >-
  React and TypeScript design and implementation rules. Load before planning or writing
  React code: components, hooks, forms, routing, state and server state.
  Project conventions outrank it.
---

# React and TypeScript craft

Never add a library the approved plan does not name: no state manager, form library, data layer or UI kit.

## Design

Respect the project's existing conventions: file layout, component style, styling approach, state
approach, data-fetching approach, naming.

Do not introduce Redux, TanStack Query, another state library, another router or a new architecture
if the project does not need it. If the project already has a server-state library, use it; if it
fetches with plain hooks and that is working, do not migrate it as a side effect of this change.

Type safety is a design concern: no `any` at API boundaries, no casting away a real mismatch.

## Decisions to check

Settled by the repo → follow it. Open → the user decides: which component owns which state, what is
derived rather than stored, the shape of the data the component actually needs, where fetching
happens, cache and invalidation behaviour, optimistic updates, error and retry behaviour, loading
and empty rendering, form validation and submission semantics, type boundaries against the API, and
the test strategy (which behaviour is tested through RTL and at what level).

## Implementation

- Type safety: real types at the API boundary, no `any`, no cast that hides an actual mismatch,
  props and hook returns explicitly typed where the project does.
- Clear components: one responsibility, presentational logic separated from data access the way the
  project separates it, no giant component doing everything.
- Predictable state: derive instead of duplicating, keep state where it is owned, no state that can
  disagree with itself, no effect used as a substitute for a derived value.
- Handle **loading, error and empty** states explicitly — never render into an undefined value.
- API handling: correct request shape, cancellation/abort where the project does it, cache
  invalidation consistent with the existing pattern, no fetch in a place the project does not fetch.
- Accessibility: real semantic elements, labelled controls, keyboard reachable, focus managed on
  dialogs and route changes, no click handler on a non-interactive element.
- Testability: no logic that can only be reached through DOM coincidence.
