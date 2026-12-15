## Types, ownership, and interfaces

Generated from the [canonical section](../rust-backend-style.md#types-ownership-and-interfaces); edit that source and regenerate.

### Model valid states directly

Use enums for mutually exclusive states, kinds, and outcomes. A boolean should
describe an independent yes/no fact. Multiple optional fields should not encode
alternatives that cannot coexist.

For variants with their own behavior or invariants, wrap a named concrete type:

```rust
enum JobState {
    Queued(QueuedJob),
    Running(ActiveJob),
    Completed(JobReceipt),
}
```

Put variant-specific validation on the wrapped type. Let the enum dispatch shared
operations. Simple statuses and data-only variants can remain simple. Persisted
events can have stricter payload rules in the repository's eventing guide.

Match domain enums exhaustively. Use an unknown variant only when the external
protocol requires forward compatibility and defines safe handling. Convert
strings, numbers, and flat optional wire fields into validated domain values at
the boundary.

Use a newtype when it prevents ambiguity or protects validation, units, or
security meaning. Distinguish IDs that authorization code could confuse.
Use typestate only when it prevents a material invalid transition.

Retain parsed domain types through internal calls. Pass a URL, identifier, or
parsed token as its validated type instead of converting it back to a string and
reparsing later. Use `Option` for genuine absence; do not substitute empty
strings or unusable default objects. Require a value when the callee cannot
operate without it.

Keep correlated values together. Let a collection derive its total instead of
accepting an independent total the caller must synchronize. Use a named result
when a tuple would obscure the relationship between its values.

Serde decoding and database rehydration must preserve constructor invariants.
Private fields and a validating `new` method do not make a derived deserializer
validate input. Use validated conversion or custom decoding when necessary.

For known external payloads, define the fields needed by the operation using
Serde types. Use derives, tags, and conversion attributes before handwritten
serialization. Keep `Value` for genuinely open data or a justified compatibility
boundary. Verify the actual external schema before inventing a model.

### Keep data accessible and invariants protected

Expose fields directly on plain records, commands, read views, and wire values.
Keep fields private when operations must preserve an invariant. Keep the type's
overall visibility as narrow as its callers permit.

Avoid trivial getters, setters, and convenience `Deref` implementations.
Prefer meaningful domain operations. A read-only accessor can be justified when
callers need information from protected state; explain the invariant and need.

Keep items private unless production callers require access. Do not expose
implementation details solely for tests. Use existing test-only surfaces where
the repository defines them. A repository's documented integration-test exports
are local exceptions, not permission to make every module public.

### Make ownership express intent

- Borrow when an operation only inspects a value or mutates it temporarily.
- Take ownership when retaining, consuming, or transferring the value.
- Pass small `Copy` values by value.
- Remove clones that only compensate for an unnecessarily consuming signature.
- Consume finished collections with `into_iter` or `into_values` instead of
  iterating borrowed values and cloning them.
- Keep necessary clones explicit, especially for shared handles or snapshots.
- Do not accept a reference merely to clone the entire value immediately.

Use `as_*` for borrowed projections and `into_*` for consuming conversions.
Use `From` for infallible, lossless conversions and `TryFrom` for fallible ones.
Use `view()` only for an actual read or persistence boundary.

Prefer compatible derives for equality, ordering, and hashing. If these traits
need custom implementations, test their relationships. Ordering equality must
agree with equality; equal values must hash equally.
