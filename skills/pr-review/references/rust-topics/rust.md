## Readable Rust and module boundaries

Generated from the [canonical section](../rust-backend-style.md#readable-rust-and-module-boundaries); edit that source and regenerate.

Import project items at module scope. Call them by short name, using a clear
`as` alias for collisions. Do not scatter `crate::...` paths inside functions.
Let the repository's formatter determine mechanical layout.

Choose names that identify the operation or domain concept. Avoid redundant
capability names across adjacent modules and names that imply ownership the
module does not have. Use existing domain vocabulary consistently.

Prefer direct branches, `?`, and clear iterator stages over compressed control
flow. A `filter` followed by `map` can communicate intent better than a fold with
several responsibilities. Use a fold when accumulation is the actual concept.
An early return should make the successful path easier to follow.

Use `find` when the result is one optional match and `entry` for a map update
that otherwise repeats lookup/insert logic. Bind a checked `Some` or `Ok` once
instead of testing it and unwrapping later. Use `inspect_err` for observation
that preserves an error, and `map_err` when converting it.

Prefer named, typed operation arguments over maps of magic keys at public domain
boundaries. A transport adapter can still build a map internally. Reuse library
operations such as request `.json()` or `.bearer_auth()` instead of duplicating
their serialization or header mechanics.

Extract shared behavior after establishing that the variants have the same
meaning. Two similar expressions do not justify a framework. Conversely, do not
copy an existing URL parser, HTTP client builder, or domain conversion into a
second module without a concrete reason.

Follow the target repository's actual layout and keep responsibilities clear at
each boundary:

- Keep transport/HTTP handlers thin (parsing, authorization, response mapping);
  put business decisions in domain or service modules.
- Keep SQL, connection pooling, and storage queries in dedicated store modules.
- In CLIs, separate argument parsing, input validation, transport/API calls,
  credential/config persistence, and output rendering/redaction.
- Keep `main.rs` focused on configuration, tracing, and process startup.
- Use existing shared utilities before adding module-local replacements.
