---
name: android-craft
description: >-
  Android and Kotlin design and implementation rules. Load before planning or writing
  Android code: ViewModels, coroutines and Flow, Compose or XML UI, Room, Retrofit, Hilt.
  Project conventions outrank it.
---

# Android and Kotlin craft

## Detect the UI toolkit first

Before proposing anything, establish from the real sources whether the project is
`Compose` · `Views/XML` · `Hybrid`, and which screens fall on which side.

**Never migrate XML to Compose out of preference.** If the change lands on an XML screen, design it
in XML. Only introduce Compose where the project already uses it, or where the plan explicitly says
the migration is the requested work.

## Design

Prioritise lifecycle correctness, coroutine correctness, immutable UI state, explicit error states,
separation of concerns and testability. Do not add a library the project does not need.

## Decisions to check

Settled by the repo → follow it. Open → the user decides: the immutable UI state model and who owns
it, which layer each responsibility belongs to, coroutine scopes and dispatchers, cancellation, what
is cold vs hot, lifecycle-safe collection, configuration-change and process-death survival, error
and retry behaviour, offline and caching semantics, Room schema and migration, Retrofit/OkHttp
contract and interceptors, DI wiring and scoping, and the test strategy (pure unit vs Room in-memory
vs Compose UI vs instrumentation).

## Implementation

- **Lifecycle correctness**: no work leaked past the owner's lifecycle, collection with
  `repeatOnLifecycle` / `flowWithLifecycle` where the project does, state that survives
  configuration change and process death when the plan requires it, no `Activity`/`Context` leak.
- **Coroutine correctness**: the right scope (`viewModelScope`, a supervised app scope, a
  worker scope), explicit dispatchers, no blocking call on the main dispatcher, cancellation
  respected, no `GlobalScope`, exceptions handled rather than swallowed.
- **Immutable UI state**: a single state type per screen, updated atomically; loading, error and
  empty states explicit; no boolean soup that can represent an impossible combination.
- Room: correct queries and indices, a migration whenever the schema changes, suspend or Flow DAO
  functions consistent with the project.
- Retrofit/OkHttp: correct contract types, timeouts and interceptors following existing setup, no
  network on the main thread.
- Separation of concerns: UI renders state and emits events; the ViewModel holds state; data access
  lives in the data layer.
- Security: no secrets in source or resources, no sensitive data in logs.
- Testability: logic reachable without an emulator wherever it reasonably can be.

## Verification

Run the real Gradle tasks. Instrumentation tests need a device or emulator: if none is available, say so.
