---
name: upstream-fork-sync
description: Bring upstream releases into a fork through merge-commit sync PRs, resolve conflicts in a signed merge, and restack open PRs afterward. Use when a sync PR opens, when a fork falls behind its upstream, or when asked to sync, update, or rebase a fork onto an upstream release.
---

# Upstream fork sync

A fork follows its upstream one release at a time. Each release lands on the fork's `main` through a sync PR that is merged with a merge commit. The fork's `main` is never rebased or force-pushed.

Record each fork you maintain this way, so the commands below have concrete values:

| Fork | Upstream | Release tags | Sync workflow |
| --- | --- | --- | --- |
| `<owner>/<fork>` | `<upstream-owner>/<repo>` | `<tag-pattern>` (for example `v*`) | `.github/workflows/upstream-sync.yml` |

## Rules

- Sync to upstream release tags, not to upstream `main`.
- Merge a sync PR with **Create a merge commit**. Never squash or rebase it. Both rewrite upstream commits, so the next sync conflicts with code that is already present.
- This is the only exception to the merge rule in [`commit-history`](../commit-history/SKILL.md). Feature PRs still squash or rebase.
- Never rebase, force-push, or lift protection on the fork's `main`. A rewrite orphans every SHA that other repositories pin to the fork.
- Merge once CI passes and the PR describes any conflict resolution. Use `gh pr merge --admin --merge` when branch protection or missing reviews would otherwise block it; the PR is the record. Never lift protection.

## Open the sync PR

A scheduled sync workflow opens `chore(sync): merge upstream <tag>` from a `sync/<tag>` branch that points at the upstream tag commit.

```sh
gh pr list -R <owner>/<fork> --state all --search "merge upstream in:title"
```

When no PR exists for the latest release, start the workflow. Omit `-f tag=...` to use the latest release that matches the tag pattern.

```sh
gh workflow run upstream-sync.yml -R <owner>/<fork> -f tag=<tag>
```

A closed sync PR means someone skipped that release on purpose. Do not reopen it without asking.

## Check the sync PR

1. When `main` requires signed commits, confirm every incoming commit has a verified signature:

   ```sh
   gh api "repos/<owner>/<fork>/compare/main...<upstream-owner>:<repo>:<tag>" \
     --jq '[.commits[].commit.verification.verified] | group_by(.) | map({(.[0]|tostring): length}) | add'
   ```

   If any commit is unverified, stop and tell the user. Do not lift protection.
2. Start CI. CI does not run on PRs that `GITHUB_TOKEN` opens. Close and reopen the PR with your own account:

   ```sh
   gh pr close <n> -R <owner>/<fork> && gh pr reopen <n> -R <owner>/<fork>
   ```

3. Check mergeability with `gh pr view <n> -R <owner>/<fork> --json mergeable,mergeStateStatus`. If it is `CONFLICTING`, resolve the conflicts as below.

If the repository uses an automated reviewer such as CodeRabbit, configure it to skip titles that contain "merge upstream". Human review covers the conflict resolution and the CI results.

## Resolve conflicts

Resolve conflicts in a signed merge commit on the sync branch. Work in a clean worktree. The commands use `fork` for the fork remote and `upstream` for the upstream remote; replace them with the local remote names.

```sh
git fetch fork main "sync/<tag>"
git fetch upstream "refs/tags/<tag>:refs/tags/<tag>"
git worktree add -b "resolve/<tag>" ../<repo>-sync fork/main
cd ../<repo>-sync
git merge --no-ff -S -m "chore(sync): merge upstream <tag>" "<tag>"
```

- Keep upstream's change and re-apply our behavior on top of it. When the two cannot coexist, stop and ask the user.
- Fix a conflict in our own code in the same way it would be fixed in a feature PR. Do not revert upstream changes to make our patch apply.
- Finish with `git add` and `git commit -S --no-edit`. Then run the checks that the touched areas require, as listed in the repository's `AGENTS.md`.
- Inspect the resolution with `git show --remerge-diff HEAD`, and include a summary in the PR description.

The merge commit descends from the tag commit, so the push to the sync branch is a fast-forward:

```sh
git push fork HEAD:"sync/<tag>"
```

An SSH remote can push upstream workflow changes. An HTTPS token needs the `workflow` scope: run `gh auth refresh -s workflow`.

## After the merge

1. Rebase open PR stacks onto the new `main`, using [`github-stacked-prs`](../github-stacked-prs/SKILL.md). Rebase locally so signatures survive, confirm them with `git log --format='%h %G? %s'`, and revalidate each changed layer.
2. Pushing rewritten PR branches needs `--force-with-lease`. Rewriting a PR branch is normal; rewriting `main` is not.
3. Repin the fork's revision in downstream repositories only when the release is needed there. Old pins stay valid because `main` is never rewritten.

## Troubleshooting

| Signal | Cause | Action |
| --- | --- | --- |
| The workflow fails at `gh pr create` with "GitHub Actions is not permitted to create or approve pull requests" | The repository or organization setting blocks `GITHUB_TOKEN` from opening PRs | Allow GitHub Actions to create pull requests in the repository or organization Actions settings (or in the infrastructure code that manages them), then rerun the workflow |
| The workflow fails at `gh api ... git/refs` | The token cannot write refs | Confirm the workflow has `contents: write`, then rerun it |
| Merging is blocked by "Commits must have verified signatures" | An upstream or resolution commit is unsigned | Re-sign your resolution commit. For an unsigned upstream commit, stop and ask the user |
| The sync PR lists our own commits | The `sync/<tag>` branch does not point at the upstream tag or a merge of it | Point the branch at the tag commit: `gh api -X PATCH repos/<owner>/<fork>/git/refs/heads/sync/<tag> -f sha=<tag-sha> -F force=true`. The workflow does not replace a branch that exists |
| A rebased stack layer conflicts after the sync | Upstream changed code that the layer also changes | Fix the owning layer and cascade upward, as `github-stacked-prs` describes |
