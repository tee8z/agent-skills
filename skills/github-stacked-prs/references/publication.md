# Create, publish, link, or adopt a stack

Read before these operations. Preserve the authorization, layer sequencing,
diff-size, and review-state requirements in `SKILL.md`.

## Publish during implementation

Finish, validate, commit, and push the bottom layer; initialize and publish it:

```sh
gh stack init --base <trunk> <bottom-branch>
gh stack submit --auto
```

Only then branch its consumer from it. Implement, validate, commit, and push
that layer; add and publish it before implementing the next consumer:

```sh
gh stack add <next-branch>
gh stack submit --auto
```

Repeat bottom-to-top, branching from the immediately preceding layer.

`--auto` without `--open` creates new PRs as drafts. Existing PRs retain their
review state; explicitly return incomplete PRs to draft. Interactive submission
defaults new PRs to ready for review, so verify every PR's state.
Use `gh stack submit --auto --open` only when every submitted PR is review-ready.

## Link existing PRs

Verify bases and linear history, then link bottom-to-top:

```sh
gh stack link --base <trunk> --open <bottom-pr> <middle-pr> <top-pr>
```

Omit `--open` when any linked PR must remain a draft. Linking creates remote
metadata, not local tracking. Before later local operations, adopt bottom-to-top
and submit:

```sh
gh stack init --base <trunk> <bottom-branch> <middle-branch> <top-branch>
gh stack submit --auto
```

Verify the resulting remote stack and each PR's state after publication or linking.
