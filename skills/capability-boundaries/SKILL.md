---
name: capability-boundaries
description: Structure non-deterministic and I/O side effects behind narrow injectable capability boundaries (Live R -> Test R) across Rust, TypeScript, Python, and Go so core logic runs identically under deterministic zero-network test doubles and live production implementations. Use when designing services, CLIs, controllers, or libraries, refactoring untestable I/O-coupled code, or deciding between Test R and live integration harnesses.
---

# Capability Boundaries (`Live R -> Test R`)

Push non-deterministic and external side effects to the edges behind narrow, domain-owned capability interfaces (`R`). Run core business logic identically under a deterministic, zero-network, zero-wait `Test R` in the fast inner loop and under `Live R` in integration runs and production.

Load only the language reference you need:
- [Rust](references/rust.md)
- [TypeScript](references/typescript.md)
- [Python](references/python.md)
- [Go](references/go.md)

Current repository instructions (`AGENTS.md`, README, style guides, CI config) always govern over generic defaults.

## Core Pattern

```text
Inputs / Config ──► Domain Logic (pure or parameterized over R)
                         │
                         ▼ narrow capability interface R
                ┌────────┴────────┐
                │                 │
             Live R            Test R
     (OS, clock, HTTP,    (in-memory stateful fake,
      subprocesses, DB)    virtual clock, seeded RNG)
```

Capabilities to isolate behind `R` whenever domain logic branches on their behavior or timing:
- **Time & scheduling:** wall clock, monotonic elapsed time, timers/sleeps, backoff delays.
- **Entropy & identity:** RNG, UUID/nonce generation, temporary-name derivation.
- **External processes & OS effects:** subprocess execution, signal delivery, environment lookups.
- **Network & remote services:** HTTP/GraphQL/gRPC clients, Git/forge APIs, message relays, object stores, payment/webhook endpoints.
- **Persistence boundaries (when orchestration logic is tested independently):** repositories, outbox stores, distributed locks—while keeping real SQL/constraint tests on disposable databases.

## Five Design Rules

1. **Model domain operations, not raw transport clients.**
   Expose `PullRequestForge::merge_head` or `CommandRunner::run`, not a thin wrapper around raw `HttpClient::send` with 40 options. Narrow interfaces keep fakes honest and prevent transport leakage into domain rules.
2. **Preserve algebraic, typed contracts across the boundary.**
   Return typed values and explicit failure categories (e.g., `Retryable`, `Permanent`, `Uncertain` / `TimedOut`) so callers handle partial failure and reconciliation identically under `Test R` and `Live R`. In Rust, pair this with wrapped-struct enums and consuming typestates (`rust-enum-typestate` / `rust-backend-engineering`).
3. **Prefer stateful in-memory fakes (`Test R`) over brittle call-order mocks.**
   A fake implements the capability's real invariants (deduplication, version checks, quota/bounds, deterministic errors) in memory. Avoid assertion libraries that verify private call counts or exact internal sequencing.
4. **Keep both implementations bounded, and keep `Test R` deterministic.**
   Enforce explicit timeouts, byte caps, and cancellation tokens in both `Live R` and `Test R`. Keep `Test R` reproducible via virtual clocks, seeded RNG, and scripted outcomes—never hide `sleep`, `now()`, or ambient globals inside domain logic or test doubles.
5. **Do not invent mock-only ceremony.**
   Add a capability boundary where a real non-deterministic, external, or slow effect exists. Keep test doubles domain-owned and gated to test scope (`#[cfg(test)]`, `test-utils`, test packages, or `pytest` fixtures) rather than widening production APIs.

## When to Use `Test R` vs. a Real Harness

Do not mock away the exact contract you are trying to prove.

| Verification Target | Preferred Boundary | Why |
| --- | --- | --- |
| State machines, retries, backoff, idempotency, budgets, timeouts, cancellation, policy/authz decisions, uncertain-outcome reconciliation, CLI command planning | **`Test R` (in-memory fake + virtual clock)** | Runs in milliseconds, covers edge/failure sequences deterministically without network or sleeps. |
| SQL queries, schema migrations, indexes, unique/FK constraints, transactions, FTS, isolation levels | **Real disposable DB** (temp SQLite file or ephemeral Postgres) | Fakes cannot catch SQL syntax, planner, collation, migration, or lock bugs. |
| Filesystem containment, symlinks, `O_NOFOLLOW`, FIFOs, process-group signals, pipe EOF/backpressure | **Real local OS harness** on a `TempDir` | Kernel semantics cannot be faithfully simulated in memory. |
| HTTP routing, auth middleware, JSON/Protobuf wire framing, streaming/SSE | **Real router or loopback (`127.0.0.1:0`) test server** | Exercises real serialization, headers, status codes, and body limits. |
| UI layout, keyboard focus, visual rendering, accessibility | **Real headless browser** (Playwright / Chromium) | DOM mocks miss CSS layout, focus traps, and rendering regressions. |
| Third-party API drift, live credentials/OAuth, DNS/TLS, production telemetry | **Live smoke check** (outside unit/PR inner loop) | Verifies external reality without making PR tests flaky or credential-dependent. |

## Refactoring Checklist

When extracting a capability boundary from tightly coupled code:
1. Identify every direct call to clock, RNG, `std::process`/`subprocess`/`exec`, network client, or global singleton inside the decision logic.
2. Define the smallest capability interface (`1–5` methods) that expresses what the domain needs—not how the transport works.
3. Wrap the existing production call in `Live*` without altering wire formats, timeouts, or error semantics.
4. Implement one reusable `Fake*` / `Test*` double with controllable clocks, fault injection (transient failure, timeout, conflict, partial write), and observable state inspection.
5. Keep at least one focused local harness test exercising `Live*` at the real OS/loopback/DB boundary so the adapter itself stays verified.
