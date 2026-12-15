## Tests that demonstrate behavior

Generated from the [canonical section](../rust-backend-style.md#tests-that-demonstrate-behavior); edit that source and regenerate.

Name tests after observable outcomes. Assert actual values, error categories,
payloads, filtering, and transitions. Choose fixture sizes that make a missing
limit or authorization filter fail. Preserve existing scenarios when adding
new ones.

Keep focused rule tests beside the owning code. Put wire, router, process, and
platform behavior in the repository's integration suite. Test at the narrowest
boundary that can demonstrate the guarantee.

Use real disposable databases for store behavior. Use local HTTP test servers
for providers. Keep tests independent of developer state and live services.
Prefer domain-owned substitute implementations over new mock-only traits; gate
shared substitutes with the repository's established test-only feature (for
example, `test-utils`).

Call routers directly when testing request/response behavior. Use sockets for
actual networking or lifecycle guarantees, and bind test listeners to port `0`.
Coordinate tasks explicitly, use paused Tokio time for timers, and bound real
waits. Cancel and await test tasks and clean up temporary resources.

Choose cases from the changed guarantees:

| Change | Cases that usually matter |
| --- | --- |
| Authorization | Allowed and denied actors; wrong tenant/scope; scoped grants; token/API-key differences |
| Input or encoding | Invalid values, bounds, unknown values, exact stable encoding, historical decoding |
| Numerics & units | Unit mismatch, overflow, underflow, rounding boundaries, zero and maximum values |
| Database | Real query execution, filters, constraints, concurrent access, existing-row upgrades |
| Events and effects | Replay, duplicates, conflict reload, already-exists, effect-success/record-failure, uncertain submission |
| Tasks and queues | Saturation, cancellation, startup failure, draining, restart recovery |
| Secrets and CLI | Trust-origin isolation, redaction, file permissions, terminal restoration, deadline and interruption |
| Public API | Runtime/schema agreement, legacy defaults, error codes, PATCH distinctions, pagination compatibility |

Use properties or fuzzing when input combinations warrant them. Do not add tests
that merely execute lines or mirror helper implementation. Do not split functions
or weaken assertions to improve a coverage or complexity score.
