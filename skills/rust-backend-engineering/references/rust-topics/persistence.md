## Persistence and migrations

Generated from the [canonical section](../rust-backend-style.md#persistence-and-migrations); edit that source and regenerate.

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
