## Dependencies, documentation, and performance

Generated from the [canonical section](../rust-backend-style.md#dependencies-documentation-and-performance); edit that source and regenerate.

Add dependencies for current use and enable required features at the consumer.
In a Cargo workspace, declare shared dependencies at workspace level and test
affected packages separately; workspace feature unification can hide missing
features.
Keep `Cargo.lock` current and inspect meaningful transitive changes.

Use the pinned toolchain and existing lint configuration. Prefer a narrow
`#[expect(lint, reason = "...")]` exception when justified. Explain why the
simpler compliant implementation is unsuitable. Do not enable broad new lint
groups or apply unrelated mass cleanup as part of a feature.

Document invariants, trust boundaries, lifecycle, surprising choices, and public
contracts. Explain why a decision is necessary rather than narrating syntax.
Keep one maintained explanation per topic and link to it. Update the owning
documentation with behavior changes. Label planned behavior honestly and assign
ownership to remaining work.

For public Rust APIs, document error, panic, safety, cancellation, and side-effect
behavior where applicable. Check examples and doctests separately when the
normal test runner does not cover them.

Measure before optimizing a hot path. Record the workload, baseline, and result.
Use representative data and release builds. Check allocation, memory, query,
latency, and contention effects where relevant. Keep correctness checks intact.

Coordinate changes across repositories through their owning contracts. Identify
deployment order, compatibility during overlap, and recovery after partial
rollout. Do not assume services, CLIs, and downstream consumers deploy together.
