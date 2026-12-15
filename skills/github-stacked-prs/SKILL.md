---
name: github-stacked-prs
description: "Use for dependent GitHub PR stacks or features needing layered review: plan, create, link, review, rebase, or merge. Excludes single or independent PRs."
metadata:
  short-description: Build reviewable GitHub PR stacks
---

# GitHub Stacked Pull Requests

Use a formal stack for dependent, separately reviewable layers; one PR for
cohesive work; independent PRs when changes can land in any order. Planning
does not authorize remote changes, history rewrites, review requests, or merges.

The bottom PR targets trunk; each higher PR targets the preceding branch.
Keep branches in one repository with linear history, foundations below
consumers, and one purpose per layer. Include focused tests, no higher-layer
dependencies, no duplicated changes, and no unrelated work.

## Build As A Stack

During implementation, finish and validate a coherent layer, commit and push it,
open its PR, then branch its consumer from it. Reassess boundaries as work
emerges. Do not accumulate layers on one branch and defer splitting until the
end. Without publication authorization, keep separate local branches and report
the unpublished stack. Keep incomplete PRs in draft.

Target no more than **1,000 changed lines** (additions plus deletions) per PR
as a strong default.
Check against the actual PR base during implementation and before publication.
Split oversized work into cohesive layers where safe; otherwise explain why
splitting the coherent change would be unsafe in its PR description.

When splitting existing work, inspect commits and publication state; reuse
coherent boundaries. Rewrite only unpublished, recoverable history with authorization.
Preserve shared history. If shared work lacks clean boundaries, ask whether to
create new layer branches or keep one PR.

## Review Each Layer

State stack position and dependency in every PR. Inspect and test isolated
layers and the full stack. Fix the owning layer and cascade changes upward;
do not duplicate a fix belonging above the reviewed layer. After rebases,
recheck unresolved conversations, including outdated locations. Early docs
must not claim later behavior is deployed.

Use `ste-system-docs` for technical PR descriptions when installed.
State behavior and validation concisely; prefer a small diagram or table when
it replaces lengthy explanations of layers or dependencies. Apply these writing
rules directly if that skill is unavailable.

Follow the repository's review states, using [`pr-review`](../pr-review/SKILL.md)
when installed. Where the repository uses CodeRabbit (or a similar automated
reviewer), mark completed PRs ready for it after required validation, unless
the user requests draft status, and add `human review wanted` only after it
approves the current revision. Remove that label when changes leave the
approval absent or required validation incomplete; return unfinished
implementation or fixes to draft.
Apply these states to every layer, including those changed by cascading rebases.

## Operation Details

Check `gh stack --help` before mutations: the commands are in public preview.
If unavailable, use GitHub's website unless installation is authorized.

- Before creating, publishing, linking, or adopting stacks, read
  [publication recipes](references/publication.md).
- Before rebasing, pushing updates, or merging, read
  [update and merge requirements](references/update-and-merge.md), including
  signing, conflict recovery, and partial-push handling.

After mutations, verify trunk, stack metadata, PR order, bases, heads, linear
history, required signatures, reviews, comments, and checks. Use `gh stack view`
only for locally tracked stacks; inspect GitHub for remote-only links.

Merge only after the included layers' checks pass, with a confirmed merge method
and highest included layer. [`commit-history`](../commit-history/SKILL.md) covers
when you may merge, including `gh pr merge --admin`. If command behavior differs, consult
[GitHub's documentation](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests)
and preserve these invariants.
