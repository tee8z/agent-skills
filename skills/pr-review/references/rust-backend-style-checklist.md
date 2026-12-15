# Rust and backend style checklist

Read once per task; reuse for the final diff. Current repository instructions and
quality guides govern. Existing deviations do not override them; historical review
preferences apply only within their documented scope.

Read linked topics only when the change touches them:

- [Design](rust-topics/design.md), [types](rust-topics/types.md), [Rust structure](rust-topics/rust.md):
  extend the owning domain; justify abstractions, preserve valid states, and keep
  ownership, visibility, conversions, and business decisions clear.
- [Errors](rust-topics/errors.md), [HTTP/auth](rust-topics/http.md):
  retain actionable failure distinctions. Authorize with validated tenant identity
  and narrow grants; missing identity or empty filters must not broaden access.
- [Persistence](rust-topics/persistence.md): preserve old rows, omitted defaults,
  wire/storage contracts, and compatibility while mixed versions run.
- [Events](rust-topics/events.md): preserve serialized/signature contracts. Handle
  replay, duplicates, cancellation, restart, and ambiguous effects with durable
  state or reconciliation; distinguish retryable from permanent failure.
- [Numerics & units](rust-topics/numerics.md): use typed units, integer base values,
  checked conversions, explicit rounding, and boundary tests.
- [Concurrency](rust-topics/concurrency.md), [secrets](rust-topics/secrets.md):
  bound work and shutdown at the enforcing boundary, across replicas when needed.
  Keep secrets out of logs and configuration committed to Git.
- [Tests](rust-topics/tests.md), [validation](rust-topics/validation.md):
  prove changed behavior and important failures; preserve regression assertions.
  Run required gates and disclose unverified boundaries.
- [Maintenance](rust-topics/maintenance.md), [review](rust-topics/review.md):
  keep docs/artifacts accurate and changes focused. Explain required exceptions
  with production need, alternatives, and validation. Report findings with location,
  consequence, rule, and correction; resolve applicable findings before completion.

Use `ste-system-docs` for concise PR descriptions and useful visuals. Follow
`pr-review` for readiness: if the repository uses CodeRabbit (or a similar
automated reviewer), human handoff requires its approval of the current revision.
Neither readiness nor this checklist authorizes deployment or merging.

The [complete guide](rust-backend-style.md) supports comprehensive reading.
