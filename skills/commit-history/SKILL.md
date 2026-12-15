---
name: commit-history
description: Keep Git history linear, with one focused commit per feature PR. Use when committing, amending, squashing, rebasing, force-pushing, or merging PR branches. Pair with git-commit-policy for message format and signing.
---

# Commit history

Prefer a clean, linear history. A merged feature PR normally lands on the default branch as one commit, so the history reads in order and any feature can be reverted on its own. Use [`git-commit-policy`](../git-commit-policy/SKILL.md) for message format and signing; this skill covers the shape of the branch.

## Shape the PR branch

- Branch from the current remote default branch. Never commit directly to `master` or `main`.
- Commit as often as useful while working. Before requesting review, fold fixups, review responses, and work-in-progress commits into the commit they belong to.
- Keep a feature PR to one commit. Use more only when each commit is a meaningful, buildable step that a reviewer benefits from reading separately, such as a mechanical rename before a behavior change. When a PR needs several independent layers, consider a stack with [`github-stacked-prs`](../github-stacked-prs/SKILL.md) instead.
- Never list an agent, model, or tool as an author or co-author. Do not add `Co-Authored-By:` trailers, "Generated with" lines, or similar attribution to commit messages or PR descriptions, even when a tool supplies them by default.
- The final message describes the change as merged, not its review iterations. Rewrite the subject and body when the PR's scope has changed.
- Update from the default branch by rebasing, not merging: `git fetch origin && git rebase origin/master`. Do not add merge commits to a PR branch.

To squash a branch into one commit without an interactive editor:

```sh
git fetch origin
git reset --soft "$(git merge-base HEAD origin/master)"
git commit -S
```

To fold a fixup into an earlier commit of a multi-commit branch, use `git commit --fixup=<sha>` and then `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash origin/master`.

## Force-push safely

- Rewriting your own PR branch is expected. Push with `git push --force-with-lease`, never plain `--force`.
- Never force-push or rewrite `master`, `main`, a release branch, or commits already merged into them.
- Before rewriting a branch someone else has pushed to or builds on, coordinate with them. Some reviewers prefer to see review fixes as new commits; push fixups during review and squash before merge when asked.
- Rebase locally when signed commits are required; GitHub's server-side rebase creates unsigned commits. After rewriting, confirm the remote matches local and that signatures survived with `git log --show-signature`.

## Merge

Merge with **Squash and merge**, or **Rebase and merge** when the branch is already a single clean commit or a deliberate sequence. Do not use **Create a merge commit**. The one exception is an upstream sync PR in a fork, which [`upstream-fork-sync`](../upstream-fork-sync/SKILL.md) covers. Merging is a separate action from committing. You may merge your own PR once its required checks pass; use `gh pr merge --admin` when branch protection or missing reviews would otherwise block it. The PR is the record of what was merged. Merge other people's PRs only when the user asks.
