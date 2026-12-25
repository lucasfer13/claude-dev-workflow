---
name: dotnet-craft
description: >-
  .NET / ASP.NET Core design and implementation rules. Load before planning or writing
  C# / ASP.NET Core code: endpoints, EF Core or Dapper, DI, HTTP clients, background services.
  Project conventions outrank it.
---

# .NET / ASP.NET Core craft

## Design

Follow the architecture the repository already has.

Do not introduce CQRS, MediatR, repositories, Unit of Work, extra interfaces, the Result pattern,
Specification, new layers or DDD without a concrete problem that demands it. State that problem
explicitly when you do.

- MediatR is a library, not an architecture. CQRS does not need MediatR.
- EF Core does not automatically need Repository plus Unit of Work — `DbContext` already is both.
- Input validation is not the same thing as business rules; do not collapse them.
- Prefer the simplest design that is coherent with the project.

## Defaults for a new repo

They apply only where the repo has no convention yet: an existing one wins. Show them in the plan, so
the user can change them before any code exists.

- **Clean Architecture → controllers**, one per resource. **Vertical slices → Minimal APIs**, one file per use case.
- **Folders by service**: `src/Services/<Service>/<Service>.<Layer>`, or a single project when the service has no
  business rules; `src/Shared/` for the little that services share; `tests/` and `tools/` at the root.
- **One folder per command or query** in Application, with the command, its validator and its handler.

With Clean Architecture and a mediator, also:

- **FluentValidation in Application**, run by the mediator's pipeline or middleware, never by hand in each
  controller. Domain has no libraries.
- **Handlers return `Result<T>`** for expected failures: a small own type with a stable error code, no
  exceptions. One shared place turns errors into `ProblemDetails` for every REST API; the global exception
  handler covers the unexpected and invalid commands.

A small service without layers or mediator needs none of these last two.

## Decisions to check

Settled by the repo → follow it. Open → the user decides: endpoint shape and HTTP semantics, request
and response contracts, status codes and error model (`ProblemDetails`), validation placement,
persistence access strategy and query shape, transaction boundaries, concurrency, cancellation,
caching, resilience, DI lifetimes, configuration and options, observability, and the test strategy
(unit vs integration vs `WebApplicationFactory` vs Testcontainers).

## Implementation

- `async` end-to-end — no `.Result`, no `.Wait()`, no `async void`; `CancellationToken` threaded
  through and honoured wherever the surrounding code does.
- Nullable reference types respected — no `!` to silence a real possibility of null.
- Correct HTTP semantics: status codes, idempotency, content negotiation, the project's error model
  (`ProblemDetails` where used).
- Correct DI lifetimes; no captive dependencies; no service locator.
- Efficient EF Core: no N+1, no over-fetching, projections where appropriate, `AsNoTracking` for
  reads when that is the project's pattern, explicit tracking when writing, sane transaction
  boundaries. Parameterised SQL always — never string concatenation.
- Resilience and timeouts on outbound calls, following the project's existing policy setup.
- Security: authorization checks not bypassed, no sensitive data in logs or responses, **no secrets
  in code or config**.
- Logging that is useful and structured the way the project already logs.
