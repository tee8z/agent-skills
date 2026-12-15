# Pull request descriptions

A reviewer reads the description before the diff. It must answer four
questions: what was wrong, what changes, how you know it works, and what it
does not fix. Write for a reviewer who has not seen the conversation, the
issue, or the debugging that led to the change.

**Skim test.** A reviewer who reads only the headings, the first sentence of
each section, and the tables must get the whole story: the failure, the
change, the risk, and the proof. Put the fact that matters most first.

## Title

Use the commit subject: `type(scope): imperative summary`, lower case except
proper nouns. One PR, one subject. Rewrite it when the scope changes.

## Sections

Use these headings in this order. Most PRs need the three core sections and
one or two others. Leave a section out when it has nothing true to say; never
fill it with "N/A".

| Section | Include | When |
| --- | --- | --- |
| `## Stack` | This PR's place among dependent PRs | Stacked PRs |
| `## Problem` | The observed failure or need, with evidence | Always |
| `## Change` or `## Behavior` | What is different after merge | Always |
| `## Design notes` | Decisions a reviewer would question, and rejected options | When a choice is not obvious from the diff |
| `## Risk` | What production does when this deploys | Deploys to production, data, or shared services |
| `## Security` | What can now read, reach, or change what | Credentials, permissions, network, or input handling change |
| `## Validation` | What you ran, and its result | Always |
| `## Try it` | Steps and expected output for a reviewer | User-visible behavior a reviewer can run |
| `## Rollout` | Order, dependencies, manual steps | When merge is not the whole deployment |
| `## Rollback` | How to undo | When a plain revert does not undo it |
| `## Review exceptions` | Deliberate departures from repository rules | When the diff breaks a documented rule on purpose |
| `## Limits` | What this change does not fix, verify, or assume | When anything remains |

Use `## Behavior` when the change is visible to callers, users, or
operators. Use `## Change` for configuration, CI, and refactors. When one
rejected option is the only design question, title it
`## Why not <alternative>` instead of `## Design notes`.

### Stack

Give a table: order, PR, change, and base. Mark this PR. Add one sentence of
context that explains why the stack exists.

### Problem

- State the failure as observed: the error text, the request, the count, the
  file and line. Quote errors exactly in backticks.
- Give one concrete example from production, staging, or CI when one exists.
  Link the run, issue, or incident.
- Name the cause when it is known, with the code path
  (`crates/worker/src/providers/http.rs`). Say when it is a hypothesis.
- Say who or what is affected, and what is not.

### Change or Behavior

- Prefer a before/after table when the change has several cases, settings,
  or inputs. One row per case; include the unchanged case.
- Name exact identifiers: settings, fields, error codes, files, commands.
- State the scope: where the change applies and where it does not. For
  compatibility claims, add a "Does not change" line: no renamed columns, no
  migration, no API change.
- List documentation the PR updates as a row or a bullet, not a section.
- Describe the result after merge, not the review history.

### Design notes

One bullet per decision: the choice, then the reason, in one or two
sentences. Name the rejected option and the cost that decided it. Leave out
decisions the diff already explains.

### Risk

Say what happens in production when this deploys. Cover only what applies:

- Migrations, backfills, or schema changes, and whether a snapshot is needed.
- Restarts and expected downtime ("about 30 seconds without a relay").
- How much changes: commits, files, or services ("3 commits; only
  `crates/app-db/src/store/event.rs` changes on the relay side").
- When the effect starts, if not at merge ("none until a new AMI rolls out").

### Security

One bullet per effect: what the change exposes or protects, and to whom.
State the previous exposure, so the reviewer can see whether it widens. Name
the safer option you rejected, and why.

### Validation

- List commands you ran and their results: `cargo nextest run -p api`,
  24 passed. A plan or diff summary counts: `Plan: 0 to add, 1 to change,
  0 to destroy`.
- Name new tests by the behavior they prove.
- Say what you did not run and why (no PostgreSQL locally, needs a real
  certificate). Never imply a check you did not run.
- For infrastructure, include the plan or rendered output that a reviewer
  would otherwise run. Infrastructure PRs may title this `## Plan`.
- When an independent agent review ran, give its outcome and what you
  applied ("No blockers; two suggestions applied"), not its scores.

### Try it

Give the setup link, the exact commands, and the expected result after each
step: "Expect: exactly two lines, `APP_ORGANIZATION_ID=...` and
`APP_ENVIRONMENT_ID=...`". Use placeholders such as `ORG_ID`, and say
how to find them.

### Rollout

- Link dependent PRs with `owner/repo#number` and state the order:
  "Apply infra#1021 first."
- List manual steps exactly: which service to restart, which migration or config step to apply.
- State effects on running systems: restarts, sessions that need recovery.
- End with how to confirm the deployment worked.

### Rollback

State the order of steps when a revert alone is not enough: "Move DNS back by
reverting infra#971, then revert this PR." Say what a rollback
restores and what it cannot.

### Review exceptions

One bullet per exception: the rule, the departure, and why it is needed here.
Reviewers then see that the departure is deliberate.

### Limits

List what remains, one item per bullet: cases still unhandled, checks not
run, follow-ups, and assumptions about the environment ("`WITH TIES` needs
PostgreSQL 13 or later; staging runs 14").

## Rules

- Lead each section with the fact the reviewer needs most.
- Keep sentences to 25 words and paragraphs to one topic.
- Prefer a table or a small diagram to a long explanation.
- Use numbers, not adjectives: "52 runs, never a success", not "always fails".
- Summarize tool output; never paste it. Give the result and link the run:
  "Trivy: 0 HIGH or CRITICAL findings ([run](...))", not pull and download
  logs.
- Do not paste a generated summary, a changelog of commits, or review
  iterations. An automated reviewer such as CodeRabbit adds its own summary.
- Do not add tool or model attribution such as "Generated with".
- Keep a simple change short. Three sentences under Problem, Change, and
  Validation are enough when that is all there is.

## Examples

A complete small PR, for a workflow in a fork:

```markdown
## Problem

`Nightly` → **Publish rolling release** fails on every push to `main` in this
fork: 52 runs, never a success. The step runs `gh release edit nightly-latest`,
and the job exits with `release not found`. The `nightly-latest` prerelease
exists only upstream. Nothing in this fork reads it.

## Change

The `publish` job runs only when `github.repository == 'upstream-org/app'`, the
same guard upstream uses for `release.yml` and the canaries. The `build` job
is unchanged, so the fork still builds both musl targets.

## Why not create `nightly-latest` here

Nothing in the fork uses it, and it would add a rolling prerelease beside the
desktop releases that the in-app updater reads.

## Validation

`actionlint` passes on `.github/workflows/nightly.yml`. On the next push to
`main`, `Publish rolling release` should report **skipped**, not failed.

## Limits

This changes a file from upstream. A later upstream sync that touches the
same `if:` lines will conflict.
```

A behavior table:

```markdown
| Batch size | Before | After |
| --- | --- | --- |
| `1..=1000` | Accepted and processed | Unchanged: accepted and processed |
| `> 1000` | 500 internal error (query limit) | 400 `batch_too_large` |
| `0` | 200 empty response | 400 `empty_batch` |
```

A stack:

```markdown
| Order | PR | Change | Base |
| --- | --- | --- | --- |
| 1 | #422 | Role endpoints cannot grant or strip ownership | `master` |
| 2 | #423 | Permission edits keep the owner grants | #422 |
| 3 | **#425 (this PR)** | Transfer requires a sole owner and a member new owner | #423 |
```

Risk:

```markdown
## Risk

The prod relay moves 3 commits, from `8568ff5a8` to `42852a8eb`:

- no new migrations (`migrations/` and `schema/` are unchanged);
- no chart changes (`deploy/charts/app` is unchanged);
- the only relay-side change is `crates/app-db/src/store/event.rs` (#77).

No snapshot is needed. Expect about 30 seconds without a relay while the pod
restarts.
```

Security:

```markdown
## Security

- **Env-only, never on disk.** The profile test still scans `/home/agent`
  for the subscription and access tokens.
- **Exposure:** commands the agent runs can now read these tokens in their
  environment. They could already read them from the harness's
  `/proc/<pid>/environ` (same UID), so this documents rather than widens
  what tools can reach.
- **Rejected:** a 0600 credentials file, which breaks the no-token-in-files
  rule.
```
