## Concurrency and process lifecycle

Generated from the [canonical section](../rust-backend-style.md#concurrency-and-process-lifecycle); edit that source and regenerate.

Prefer one owner, message passing, or immutable snapshots when those structures
fit the state. Use shared mutation only with an explicit invariant and owner.

Keep synchronous lock scopes short. Release synchronous guards, including
`DashMap` guards, before `.await`. Do not re-enter a `DashMap` while holding its
guard. Protect invariants spanning multiple entries explicitly.

Keep network work outside locks protecting ordinary shared data. An async or
cross-process lock may need to span an external operation to preserve a protocol
invariant. Document that invariant, bound the wait, and check cancellation.
A CLI logout that holds the credential-refresh lock during revocation is an
accepted example; it prevents token rotation from invalidating the token being
revoked. This exception does not justify
holding arbitrary locks across I/O.

When an atomic read permits a safe fast path, avoid acquiring a mutation lock
unnecessarily. Re-read protected state after acquiring the lock. Express required
relationships between timeout constants in validation or assertions.

Retain and supervise task handles. Cancellation must reach the operation that
owns the work. Cancel and await owned tasks after startup failure and during
shutdown. Dropping a task handle alone does not stop its task.

Move blocking or sustained CPU work off async workers. Bound admission before
creating blocking jobs. Give running blocking work an explicit completion or
cancellation strategy; cancellation of its waiter does not stop it.

Use channels, notifications, barriers, or task completion to establish ordering.
Sleep only for intentional retry or polling pacing. Elapsed time does not prove
readiness or cleanup completion.

Stop admission before closing dependencies. Complete accepted work or leave it
recoverable. Bound startup and shutdown to operational deadlines. Check partial
progress before racing work against a timeout or cancellation.

In long-running services, follow the existing root/child `CancellationToken`
lifecycle and shutdown utilities. Treat unexpected component exit as service
failure. Keep liveness independent of transient dependency failures and readiness
meaningful for accepting work. Isolate health checks from saturated work pools.

In a CLI, preserve the overall deadline and Ctrl-C behavior. Cancellation exits
with the documented code and reports pending resource identity when relevant.
Tie terminal progress and temporary terminal modes to the actual operation's
lifetime. Cleanup must run on cancellation as well as success.

Keep resource cleanup separate from recovery state. A dropped guard may restore
terminal modes, but it must not erase evidence of an uncertain submitted effect.
Report uncertainty until the result and required local persistence are confirmed.
