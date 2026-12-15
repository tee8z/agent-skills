## Errors and validation

Generated from the [canonical section](../rust-backend-style.md#errors-and-validation); edit that source and regenerate.

Validate external input before domain actions. Revalidate persisted configuration,
credentials, journal entries, and database values when loading them. Reject
invalid states and relationships before they influence authorization or effects.

Bound bytes, counts, nesting, batches, queues, and concurrent work before large
allocations or task creation. A timeout alone does not bound memory or admitted
work. Define what overload returns and test that boundary.

Use errors that retain the distinctions callers need:

| Boundary | Error policy |
| --- | --- |
| Service API, domain decision, provider, or retry boundary | Typed variants, usually `thiserror`, with useful context and sources |
| Service startup/binary or internal path with no failure branching | Contextual `anyhow` can be appropriate |
| CLI-owned fallible boundary | Typed errors throughout; text conversion belongs in adapters and erasure only at top-level aggregation |

An infrastructure adapter may return `anyhow` when its caller maps all failures
to one domain outcome and no useful distinction is lost. An object-storage URL
presigner whose API caller owns the domain mapping is an example. This does not
permit erasing errors needed for retry or client decisions.

Classify errors by variants or stable codes. Do not parse presentation text.
Unavoidable legacy text matching on a third-party provider's errors belongs only
in a designated error adapter, with phrase-specific tests.

Propagate failures with `?` and intentional conversions. Add context that explains
the failed operation without exposing credentials. Do not convert a missing
required value into a permissive default, empty filter, zero limit, or success.
Reject missing required configuration during startup.

Keep absence distinct from operational failure, using `Result<Option<T>, E>`
when both are possible. A one-shot store/provider operation reports failure;
its owning retry loop decides whether to retry, stop, or record a terminal result.
Logging an error does not turn it into absence or successful completion.

Do not panic on user input or in long-lived service paths. Reserve `expect` for
documented startup/static invariants allowed by the owning guide. Tests may use
`unwrap` or `expect` where failure should fail the test; production policy does
not require awkward test error plumbing.

Keep internal causes in safe structured logs. Return the documented client
envelope and stable error category. A failure the client cannot correct should
not be presented as a client validation error.

Where the error contract defines them, clients branch on stable `type` and
optional refining `code`. Put machine-readable facts in typed `context`; keep
`detail` for display. Preserve legacy wire values when adding newer conventions.
