# Update or merge a stack

Read before rebasing, pushing updates, or merging. Preserve authorization and
shared-history constraints from `SKILL.md`; these commands do not grant permission.

## Rebase and push

Use a clean worktree and update the complete stack:

```sh
gh stack rebase
```

Resolve conflicts in their owning layer. Continue with
`gh stack rebase --continue`; abort when safe resolution is uncertain.
Revalidate affected layers and the full stack before publication.

When signatures are required, use the local CLI rebase. GitHub's server-side
rebase creates unsigned commits. Confirm local signing before the rebase, then
inspect the rewritten range before pushing:

```sh
git log --format='%h %G? %s' <trunk>..<top-branch>
```

Stop before pushing if a required signature is absent, invalid, or unexpected.

After validation and signature checks:

```sh
gh stack push
```

`gh stack push` uses force-with-lease and is not atomic. After a partial failure,
inspect every remote head before deciding how to recover. Do not assume all
branches advanced or blindly repeat the mutation.

Verify stack metadata, bases, heads, signatures, conversations, reviews, and
checks. Reapply the repository's review-state rules to every changed layer.

## Merge

Require explicit merge authorization. Confirm approvals, checks, merge method,
and the highest included layer, then use the formal stack workflow:

```sh
gh stack merge <stack-number>
```

Verify the remote result, including trunk and remaining PR bases and heads.
