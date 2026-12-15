---
name: rust-backend-engineering
description: Implement Rust backend services, libraries, and CLIs with consistent types, error handling, persistence, concurrency, security, and tests. Use for API contracts, storage migrations, retries, async lifecycle, and Rust code reviews.
---

# Rust backend engineering

Inspect the target revision, worktree, repository instructions, and affected source.
Preserve unrelated work and explain required exceptions.

## Load only what applies

Read the bundled [style checklist](references/rust-backend-style-checklist.md) once
per task, then follow its links only for the boundaries your change touches. Reuse
the checklist when reviewing the final diff.

Current repository instructions (`AGENTS.md`, README, quality guides, and CI config)
always govern over generic defaults.

## Implement and validate

1. Identify the owning crate or module and contract consumers. Extend existing
   mechanisms when they fit; justify new abstractions with a current production need.
2. Trace the affected path end to end: input/authorization → domain logic → storage
   or external effect → response/consumer. Establish compatibility for existing
   requests, tokens, events, persisted rows, mixed versions, and recovery after
   partial failure before coding.
3. Run the repository's documented checks and behavior tests, covering affected
   denied, replay, error, and compatibility paths. Report what actually ran and
   which boundaries remain unverified.
4. Review the actual diff against its intended base and fix applicable findings.
   Use `ste-system-docs` for concise PR descriptions: problem, behavior, validation,
   and limits. If that skill is unavailable, apply those writing rules directly.

Use `rust-crap-score` only when requested or required by the repository. Follow
`pr-review` when managing PR readiness. Applying migrations or deploying changes
requires explicit operational authorization.
