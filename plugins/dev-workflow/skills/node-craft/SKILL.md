---
name: node-craft
description: >-
  Node.js and TypeScript backend design and implementation rules. Load before planning or writing
  Node/TS code: HTTP APIs, WebSocket or SSE, persistence, migrations, child processes, CLIs, monorepos.
  Project conventions outrank it.
---

# Node / TypeScript craft

Read `package.json` (scripts, `engines`, `type`, workspaces), `tsconfig*` and the lint config before
writing code. Never add a dependency the approved plan does not name.

## TypeScript craft

- `strict` always. No `any`; use `unknown` and narrow. No `as` cast that hides a real mismatch;
  `satisfies` over casts for literals. No non-null `!` where a check or a thrown error is honest.
- Parse, don't validate: untrusted input (HTTP bodies, query, WS messages, env, files, child-process
  output) is parsed once at the boundary with the project's schema library into a typed value; inner code
  never re-checks it. Infer types from the schema instead of duplicating them.
- Model states with discriminated unions and exhaustive `switch` (`never` check) rather than flags and
  optional fields. Branded/opaque types for ids that must not be mixed.
- Types-only packages are imported with `import type`; respect the module system in use (ESM
  `.js` extensions under NodeNext, `type: module`), no mixed CJS/ESM tricks.
- Public functions have explicit return types; internal ones may infer. Prefer `readonly` and
  immutable data; no mutation of arguments.

## Architecture and organisation

- Layers with one-way dependencies: transport (HTTP/WS/CLI) → application/use-case → domain → 
  infrastructure adapters (DB, FS, processes, network). Transport never touches the DB driver directly
  when the project has a data layer; domain code imports no framework.
- **Composition root**: construct and wire dependencies in one place (`main`/`createApp(deps)`), pass
  them in as parameters or small interfaces. No module-level singletons, no import-time side effects,
  no hidden global state — this is what makes a server testable on port 0.
- Small modules with one reason to change; feature folders over type folders when the project does it.
  No barrel files that create import cycles; no circular dependencies.
- Patterns only where they solve a concrete problem in this code: repository/gateway for I/O you must
  fake, strategy for real variants, factory for wiring with options, adapter around third-party APIs,
  middleware/chain for cross-cutting HTTP concerns. Not a pattern because it exists.
- Pure functions for logic; side effects at the edges. Config comes from one typed, validated module
  read at startup; fail fast on invalid config.

## Runtime correctness

- **Async**: every promise is awaited or deliberately handled; no floating promises; no `async` in
  `forEach`; bounded concurrency for fan-out; pass `AbortSignal` / timeouts to network and child-process
  work where the project does. Never block the event loop with sync CPU or sync I/O on a request path
  (synchronous SQLite drivers are fine only when queries are short and the project chose them).
- **Errors**: typed/known error classes or result values at layer boundaries; map them to protocol
  responses in one place; never swallow an error silently and never leak internals (stack, SQL, paths,
  tokens) to clients. Rethrow with `cause`. Handle `error` events on **every** emitter you create or
  receive (sockets, streams, WebSockets, child processes, servers) — an unhandled `error` event kills
  the process.
- **Lifecycle**: every timer, listener, socket, file handle, DB connection and child process has an owner
  and a cleanup on close/shutdown; graceful shutdown (stop accepting, drain, close, then exit); child
  processes are not orphaned if the parent dies (verify on the target OS). No unref'd timers that hide
  leaks in tests.
- **Security**: authenticate before doing work; constant-time comparison for secrets
  (`timingSafeEqual` after equal-length check or hash); validate `Origin`/`Host` for local servers;
  parameterised SQL only, never string-built; no shell interpolation — `spawn`/`execFile` with argument
  arrays; resolve and confine file paths; never log secrets, tokens or personal data; do not pass the
  server's own secrets into child environments; set sane payload and header limits.
- **Persistence**: forward-only, transactional migrations, idempotent where possible; backups before
  destructive change when the plan says so; explicit transactions for multi-statement writes; indexes for
  real query paths; soft-delete/uniqueness rules as the plan states.
- **Logging/observability**: the project's logger, structured, no `console.log` left in code, levels
  used honestly, no PII.
- **Portability**: the target OS may be Windows — use `node:path`, never hard-code separators or
  assume POSIX signals/permissions; resolve executables to absolute paths where `spawn` needs it; close
  DB handles before deleting files in tests.

## Tooling and hygiene

- Respect the project's formatter, linter and import order; fix the lint you cause, do not disable
  rules to pass (a justified, narrow, commented disable only when the plan or rule truly cannot apply).
- Scripts, build output and copied assets (e.g. SQL files, templates) must reach the artifact `start`
  runs; clean stale build output when the build copies files.
- Monorepo: respect workspace boundaries and package `exports`; shared packages stay types/logic only
  as the plan says; do not reach across packages with relative paths.
- Keep the diff reviewable: no drive-by reformatting of untouched code, no renames the plan did not ask.

## Tests

Integration tests against a real server on an ephemeral port and a real (temp or in-memory)
DB beat mocks of your own code; fake only true external boundaries. Each test proves one claim, is
deterministic (no fixed sleeps, no shared ports, no order dependence), cleans up every handle and temp
dir (retry `rm` on Windows), and would fail if the behaviour broke. Forge hostile input for
security-relevant code (bad frames, malformed URLs, wrong Host/Origin, truncated bodies).
