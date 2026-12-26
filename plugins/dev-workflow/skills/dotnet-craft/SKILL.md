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
