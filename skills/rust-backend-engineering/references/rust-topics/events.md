## Events, retries, and external effects

Generated from the [canonical section](../rust-backend-style.md#events-retries-and-external-effects); edit that source and regenerate.

For persisted event work, read the repository's eventing guide before changing
encoding, state transitions, snapshots, consumers, or runtime behavior.

Preserve historical event decoding and signing bytes. Persisted variant names
are a storage contract. Add variants instead of renaming old ones. Add compatible
payload fields with explicit historical defaults. An alias helps new readers
read old data; it does not make old readers understand a new encoding.

Keep persisted payloads forward compatible. Do not apply `deny_unknown_fields`
to persisted events, payloads, or contexts. Deploy compatible consumers before
emitting new variants. Test historical bytes and signatures when signed data
changes; semantic JSON equality is insufficient.

Validate tenant identity before writing customer events. Take it from the
authorized organization or stored entity. Do not replace stored ownership with
identity supplied by a later command.

On an optimistic conflict, reload the entity, revalidate the transition, and
recompute the event. Retrying a stale event is safe only when its validity is
independent of intervening writes and that property is demonstrated.

Assume duplicate delivery, replay, restarts, and projection lag. Use one stable
operation ID across attempts, with durable checks of both identity and original
payload. A deterministic UUID or a read-store existence check alone does not
guarantee idempotency.

Preserve idempotency state in snapshots. Follow current snapshot migration and
history-floor rules; do not mechanically bump every version or assume all
history remains available through a normal fetch. Outside consumers, use the
documented full-history fetch path when required.

Distinguish the outcomes that drive subsequent action:

| Outcome | Required reasoning |
| --- | --- |
| Permanent rejection | Record a terminal outcome; do not retry indefinitely |
| Transient failure before an effect | Retry within the defined policy and bounds |
| Effect may have happened | Record or retain uncertainty; reconcile before resubmission |
| Confirmed effect, completion record failed | Recover from durable identity/artifacts; avoid repeating the effect |

Persist the prepared operation artifact before an irreversible external call. On
recovery, validate and reuse that recorded artifact—including its parameters and
target identity—rather than recomputing different values during replay. Retain
resource reservations while submission is uncertain; release them only when the
owning protocol confirms it is safe.

For independent batch items, record individual failures and continue where the
contract allows. For atomic batches, fail the transaction when an invariant fails.
Include reconciliation for effects whose completion notification can be lost.

A CLI that submits mutations can have a stricter local rule: never automatically
retry submission. Journal ID-bearing mutations before sending them, without
recording request bodies. Reject reused IDs with different payloads. Reconcile
the original ID; an absent projection does not prove the mutation never happened.
