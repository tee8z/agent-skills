# Rust and backend style guide

Use this guide when implementing or reviewing Rust backend work before a human
reviews the pull request. Apply it to new and changed code. Keep unrelated cleanup
outside the change unless it is necessary for correctness.

This guide provides a shared engineering baseline for Rust backend services,
libraries, and CLIs. Repository-specific rules in the target repo always take
precedence.

## How to apply the guide

Start with the compact [style checklist](rust-backend-style-checklist.md) for
routine work. Read this application section and the detailed sections for affected
boundaries when deeper guidance is needed; the complete guide remains available
for a comprehensive review.

- **Documented rules** come from the owning repository's active quality guides.
  Follow its current `AGENTS.md`, quality guide, and applicable area guides.
- **Review-derived defaults** describe accepted choices in the sampled reviews.
  Apply their reasoning when the same conditions hold. A review question alone
  does not establish a rule.
- **Repository-specific rules** name their scope. Do not transplant a database
  architecture, error policy, permission model, or release process into another
  repository merely for consistency.

Use current source to establish actual behavior, dependencies, and compatibility.
Existing deviations do not override an explicit quality rule for new code.
When implementation and documentation disagree, identify the discrepancy and
follow the active rule for the changed code. Explain necessary exceptions in the
PR. Preserve existing contracts while making the correction.

Use this document as a shared baseline, not evidence that every existing module
already conforms. Refresh repository-specific commands and conventions at the
revision being changed.

### Contents

- [Design and abstraction](#design-and-abstraction)
- [Types, ownership, and interfaces](#types-ownership-and-interfaces)
- [Readable Rust and module boundaries](#readable-rust-and-module-boundaries)
- [Errors and validation](#errors-and-validation)
- [HTTP contracts and authorization](#http-contracts-and-authorization)
- [Persistence and migrations](#persistence-and-migrations)
- [Events, retries, and external effects](#events-retries-and-external-effects)
- [Numeric conversions and units](#numeric-conversions-and-units)
- [Concurrency and process lifecycle](#concurrency-and-process-lifecycle)
- [Secrets and observability](#secrets-and-observability)
- [Tests that demonstrate behavior](#tests-that-demonstrate-behavior)
- [Dependencies, documentation, and performance](#dependencies-documentation-and-performance)
- [Repository validation](#repository-validation)
- [Before requesting human review](#before-requesting-human-review)

## Design and abstraction

Start with a concrete type and an inherent `impl`. Use the smallest structure
that expresses the production behavior. Keep authorization, operation order,
state changes, and failure handling visible to the reader.

| Need | Preferred starting point |
| --- | --- |
| Behavior on one domain value | Concrete type with inherent methods |
| A known set of alternatives | Enum with an exhaustive match |
| Replacement of one operation | Function parameter or closure |
| A real external/store substitution boundary | A narrowly scoped trait, if concrete alternatives do not suffice |
| Behavior shared by a current common algorithm | A trait expressing that actual contract |
| Rust or framework interoperability | The applicable standard or framework trait |

Explain a new project trait's production purpose. Hypothetical reuse and easier
mocking do not establish that purpose. Prefer an existing abstraction when its
semantics fit. Do not add a generic repository layer, service locator, factory,
or parallel endpoint without a current need.

Pass required dependencies through constructors or the existing application
state. A component that cannot operate without a dependency should require it
when constructed. Do not create a partially configured component that fails
later during normal use.

Extract repeated mechanics when doing so clarifies the caller. Keep the business
decision in its owning service or domain. An extraction should reduce the number
of concepts a reader must track. Avoid fragmenting one clear operation into
single-use helpers solely to shorten functions or satisfy a metric.

Put predicates and operations on the type that owns their knowledge. Callers
should not repeatedly inspect nested fields or reproduce the same enum match.
Keep an independent helper at module scope when it neither uses nor constructs
the surrounding type.

Extend existing operations with compatible defaults when practical. If a new
boundary is required, explain its ownership, callers, and failure contract.

## Types, ownership, and interfaces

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

## Readable Rust and module boundaries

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

## Errors and validation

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

## HTTP contracts and authorization

Treat request/response shapes, status codes, errors, omitted-field defaults,
pagination, and permissions as compatibility boundaries. Inspect affected
frontend, CLI, and service callers before changing them.

For new wire contracts, follow the repository's documented conventions, such as
snake_case fields and enum values, UUID identifiers, and RFC 3339 timestamps. Use
a type such as `time::OffsetDateTime` for wall-clock values and `Instant` for
elapsed time.

For API changes, read the repository's API guide and error contract where present:

- Use the project's extractors and domain error mapping.
- Require the authorization check appropriate to the operation. Authentication
  alone does not authorize a tenant or resource action.
- Keep authenticated principal, tenant/organization, scope, resource, and client
  identities distinct. Verify what each extractor carries rather than assuming
  a permission extractor holds the tenant ID.
- Scope lookups and referenced resources to the authorized tenant and scope.
  Apply consistent not-found or forbidden behavior for cross-scope references.
- Intersect requested scope filters with permitted scopes. A denied empty set
  must never become the store's representation of unrestricted access.
- Keep permission grants independent unless an implication is explicitly
  documented; do not invent implicit grant escalations.
- Validate write DTOs before side effects. Use `deny_unknown_fields` where the
  repository's API contract requires it, accounting for compatibility on existing DTOs.
- Distinguish absent, explicit `null`, and supplied PATCH values.
- Preserve old pagination contracts. Bound page sizes and use stable, opaque
  cursors for new lists.
- Return acceptance only after the command is durably written. Explain eventual
  visibility and completion separately from HTTP acceptance.

Update OpenAPI and error schemas with runtime changes. Verify route registration,
document registration, statuses, visibility tags, and operation IDs. Public/private
documentation tags do not grant access. Check affected generated CLI contracts.

For auth changes, trace the validated identity and scope through issuance,
storage, refresh, revocation, claims, and downstream enforcement. A public client
ID identifies a client; it does not authenticate it. Preserve allowed and denied
paths for user tokens and API keys, including partial flows.

Preserve account-enumeration resistance in public signup and recovery responses.
Tighter validation for newly stored email addresses must not prevent existing
accounts from signing in or recovering access. Test a valid principal with the
wrong audience, client, or scope so fixtures reach the intended authorization
check.

Use rate limits at the boundary that can enforce the required scope across
replicas. Define proxy trust before using forwarded addresses for authorization
or abuse controls. Test missing and spoofed forwarding information.

## Persistence and migrations

Keep SQL and connection handling in domain stores. Bind runtime values. Build
query structure from code-owned choices. Keep transactions short and free of
network calls or other unbounded work.

For PostgreSQL changes, read the repository's persistence guide:

- Add forward migrations with paired files in the repository's naming scheme.
  Do not edit merged migrations.
- Preserve compatibility with the previous binary during rollout. Expand the
  schema, backfill safely, transition readers/writers, then contract later.
- Check existing data before adding tighter constraints. Plan locking and
  validation separately where required.
- Follow concurrent-index and partitioned-table procedures exactly. Do not infer
  that every DDL operation can run transactionally or concurrently.
- Bound backfills and make them resumable. Document progress and recovery.
- Use text encodings for domain enums, `TIMESTAMPTZ` for timestamps, and explicit
  numeric scales. Preserve existing serialized values.
- Regenerate SQLx offline metadata against a disposable migrated database when
  query macros or their schema change. Review the generated diff.
- Execute runtime-built SQL in tests. Offline macro metadata does not validate
  `QueryBuilder` or other dynamic query paths.
- Use constraints and conflict handling to enforce idempotency. A prior read
  does not prevent a race.
- Retry the complete transaction after retryable serialization/deadlock failures.
  Re-read data and recompute decisions. Bound retries and preserve cancellation.
- Use stable, indexed pagination with a unique tie-breaker. Bound query work;
  avoid loading entire histories.
- Use the shared connection-pool setup. Budget connections across pools,
  replicas, health checks, migrations, and deployment overlap.
- Distinguish pool acquisition, statement, and lock timeouts. Route write-driving
  decisions to the primary using the repository's primary/replica routing
  convention.

For SQLite services using a single-writer and read-only pool architecture: keep
admission bounded, treat success as local commit, preserve accepted writes when
the caller cancels after admission, and distinguish explicit rejection from an
unknown outcome. Asynchronous replication does not make local commit equivalent
to remote durability.

For static SQLx query shapes, prefer checked macros and the appropriate result
cardinality. Use dynamic builders for actual structural variation. A bound
parameter represents a value, not an `ORDER BY` column or direction; choose
those fragments from typed, code-owned alternatives and test both directions.

Reuse initialized database pools and HTTP clients through their shared handles.
Avoid rebuilding a pool for each operation. Keep separate clients when their
timeout, streaming, or trust policies require distinct lifetimes.

Check interrupted migration states as well as successful application. A process
can stop after DDL succeeds but before the migration is recorded. A failed
concurrent index build can leave an invalid index. Follow the owning procedure
for retry and repair; `IF NOT EXISTS` alone cannot establish index validity.

## Events, retries, and external effects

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

## Numeric conversions and units

Use typed, unit-aware numeric newtypes when mixing units or scales could cause
bugs. Preserve unit identity alongside quantity. Prefer integer base units (such
as milliseconds, bytes, basis points, or smallest discrete units) over
floating-point numbers for exact quantities, rates, and limits.

Keep raw integers at wire or database boundaries and name their units explicitly.
Use checked conversions (`try_from`, `try_into`) and reject overflow. An existing
convenience constructor does not prove that all inputs to it are safe.

Use unit-aware checked arithmetic (`checked_add`, `checked_sub`, `checked_mul`).
Verify matching units before comparison or subtraction. Represent underflow as an
explicit domain outcome. Widen intermediate arithmetic where required, then check
the final narrowing conversion.

State and test rounding direction. Use consistent arithmetic when splitting a
total across parts. Keep rate or ratio precision consistent with database scale.
Sum underlying base values before converting for display.

Test zero, one-unit transitions, rounding boundaries, unit mismatches, and
maximum supported values. Preserve stored quantities during retries rather than
recalculating them from changed configuration.

## Concurrency and process lifecycle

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

## Secrets and observability

Use dedicated secret types and short plaintext lifetimes. When settings can be
logged, use `SecretString` or the project's equivalent for secrets in them. Borrow exposed
secrets only for the required operation and avoid unnecessary copies.

Use the project's secret wrappers or zeroizing buffers for owned key material.
Zeroization and redaction solve different problems. A zeroizing buffer does not
automatically make its debug representation safe. Ordinary `clear` does not
securely erase memory. Account for error and cancellation paths.

Do not derive ordinary `Debug` or unrestricted serialization on plaintext secret
containers. Keep tokens, credentials, and full configuration out of logs, error
messages, command arguments, and committed values. Document unavoidable
library-owned copies when they affect the change.

For CLI credentials, preserve existing native-store defaults and any explicit
file-store opt-in. Keep private files owner-only and replace them atomically
through the existing helpers. Keep credentials for different products or account
types separate. Refresh, exchange, and revoke credentials only at the recorded
authentication origin.

Set outbound HTTP timeouts. Follow the caller's redirect and retry policy.
Disable redirects on token/OAuth clients. For customer URLs, enforce destination
restrictions where connections occur, including redirects and DNS changes.
Checking for HTTPS alone does not prevent access to internal services.

Use safe Rust by default. Explain each required `unsafe` block with a preceding
`SAFETY:` comment. Cover validity, ownership, lifetime, and release as applicable.
Wrap owned external resources in a small safe interface with reliable cleanup.

In services, instrument with `skip_all` and explicitly selected safe fields.
Use the established error macro where the guide requires span error status.
Give metrics bounded labels; IDs, raw paths, and stream names do not belong in
labels. Follow metric naming and operator alert/dashboard conventions.

## Tests that demonstrate behavior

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

## Dependencies, documentation, and performance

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

## Repository validation

Check the target revision's scripts, `justfile`/`Makefile`, and CI configuration
before choosing commands. Report what actually ran and which boundaries remain
unverified.

### Focused checks while editing

Run targeted checks for the crates you touched before running full workspace
suites:

```sh
cargo check -p <package> --all-targets
cargo test -p <package>
```

### Standard Rust workspace baseline

When the repository does not define its own wrapper script, a typical baseline
gate is:

```sh
cargo fmt --all --check
cargo clippy --workspace --locked --all-targets -- -D warnings
cargo test --workspace --locked
```

Add optional checks only when the repository uses them (for example
`cargo machete --with-metadata`, `cargo deny`, `cargo nextest`, or SQLx offline
query verification against a disposable migrated database).

### Match CI scope and disclose gaps

Compare local commands against CI. A CI Clippy run may enable `--all-features`
while local runs use default features, and `cargo nextest` does not run doctests.
Add focused feature, CLI, or doctest checks when those paths change. Do not claim
that audit, coverage, fuzzing, or complexity checks passed unless they actually
ran.

When a repository tracks Change Risk Anti-Patterns (CRAP) scores, use its
maintained wrapper or the optional `rust-crap-score` skill. Meaningful tests and
simpler behavior are the remedies; line-hit tests are not.

For documentation-only changes, verify claims, commands, and links. Formatting or
compilation alone does not prove a runtime contract.

## Before requesting human review

Review the actual diff against its intended base. Trace changed behavior through
its caller, state, storage, and consumer boundaries. Use this checklist as an
internal completion check, not boilerplate to paste into every PR.

- [ ] The change belongs to the correct domain and extends existing mechanisms
      where appropriate. New abstractions have a current production purpose.
- [ ] Types express valid states. Ownership, visibility, imports, and conversions
      follow the active rules. No incidental accessor, clone, or layer obscures intent.
- [ ] Validation and typed failures preserve authorization and failure distinctions.
      Missing evidence cannot silently broaden access or report success.
- [ ] Relevant wire, storage, event, signature, migration, and rollout contracts
      remain compatible, or the change explicitly addresses the transition.
- [ ] Retried and cancelled work has a defined outcome. External uncertainty,
      duplicate delivery, and restart recovery are handled where applicable.
- [ ] Work, memory, queries, waits, and shutdown are bounded at the relevant
      ownership boundaries. Secret handling and observability are safe.
- [ ] Tests prove the changed behavior and important failure cases. Existing
      assertions remain meaningful. Required checks ran, or the limitation is explicit.
- [ ] The documentation and generated artifacts match the implemented behavior.
      The diff contains no accidental debug code or unrelated cleanup.
- [ ] Exceptions explain the production need, simpler alternatives considered,
      and validation. Where a quality guide has a Review exceptions section,
      explain each addition it lists, such as traits, accessors, unsafe blocks,
      lint exceptions, dependencies, and public items.
- [ ] The PR explains the concrete problem, resulting behavior, validation, and
      material limits. It links dependencies and rollout/recovery order when needed.
      Use `ste-system-docs` for the description. Prefer a small diagram or table
      over lengthy prose when explaining flows, state transitions, or dependencies;
      keep simple changes brief and every visual faithful to the implementation.

During agent review, report a concrete finding with its location, consequence,
applicable rule, and a useful correction. Distinguish a contract violation from
a contextual preference. An old unresolved question or an unmerged experiment
does not create a new blocker. Resolve applicable findings before declaring the
change ready, and state any remaining limitation honestly.

Also follow `pr-review`: incomplete work stays draft. Completed implementation
and validation make it ready for machine review. Request human review only after
verifying that the repository's automated review (for example, CodeRabbit)
approved the current revision. This guide does not authorize merging or deployment.
