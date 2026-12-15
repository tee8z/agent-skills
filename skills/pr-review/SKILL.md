---
name: pr-review
description: Open or manage pull requests through draft, automated review (such as CodeRabbit), and human review readiness. Use when changing review readiness or handing work to a human reviewer.
---

# PR review

Review the actual diff against its intended base and current repository rules.
For Rust/backend changes, read the bundled
[style checklist](references/rust-backend-style-checklist.md) once per task and
follow its links for affected boundaries. This skill bundles its own Rust
references.

Correct applicable findings before declaring completion. Distinguish contract
violations from contextual preferences. Report checks actually run and material
limits. Use `rust-crap-score` only when requested or repository-required; report
scope, violations, and unmeasured functions. Scores and machine approval do not
replace behavior tests and review.

Use `ste-system-docs` to write the PR description. Lead with the concrete problem
and resulting behavior, then validation and material limits. Prefer a small
Mermaid diagram or table over lengthy prose for flows, dependencies, state
transitions, or before/after behavior. Keep simple changes to a few sentences;
every visual must match the implementation. If that skill is unavailable, apply
these writing rules directly.

| PR state | Requirement |
| --- | --- |
| Draft | Implementation or required fixes remain incomplete. |
| Ready, without `human review wanted` | Implementation and required validation are complete; ready for automated review. If the repository uses CodeRabbit (or a similar automated reviewer), marking ready starts its review. |
| Ready, with `human review wanted` | Work and validation are complete; the automated reviewer, if the repository uses one, approved the current revision; human review is wanted. |

Respect an explicit request to leave a PR in draft. If the repository uses
CodeRabbit (or a similar automated reviewer), verify its **approval of the
current revision** before adding the exact label `human review wanted` (or the
repository's equivalent). A completed or pending review, or unresolved request
for changes, is insufficient. Address findings and obtain approval before human
handoff.

After every new commit, verify that approval again. Remove the label while
current approval is absent or required validation is incomplete; return to draft
if implementation or fixes are incomplete. Report the actual state. The label
requests human review; it conveys neither human approval nor merge/deploy
authorization.
