# Prepare a walkthrough

Read this when selecting scenes, running the target revision, or diagnosing setup.
Follow the authorization and credential rules in [SKILL.md](../SKILL.md).

## Understand the change and storyboard it

Inspect the target with `gh pr view <n> --json title,body,files,headRefName`,
`gh pr diff <n>`, or `git log`/`git diff <base>...<branch>`. List the user-visible
effects. Refactors, tests, and internal plumbing do not belong in the footage,
although a narration line can mention them.

For each of 3–7 scenes, identify the screen, action, and what the viewer should
notice. Establish the prerequisites:

- Account and role, such as an administrator or ordinary user.
- Required records, completed billing periods, feature flags, and other state.
- Whether showing the effect creates or changes shared data, including staging,
  shared development databases, or third-party sandboxes.

Do not fake effects that require unavailable data. A section that appears only
after a monthly job can be omitted or described conditionally: “once a billing
period closes, the bill shows…”. Disclose what could not be shown.

For several PRs, storyboard each separately and work sequentially. Running several
branches on the same ports risks showing the wrong revision.

## Run and verify the branch

Find the documented setup in README, AGENTS.md, CLAUDE.md, Makefile, package scripts,
or Docker Compose. Check the process actually serving each target port. An old
stack from another worktree can silently serve different code.

For Docker:

```sh
docker ps --format '{{.Names}}\t{{.Label "com.docker.compose.project.working_dir"}}'
```

For processes, inspect listeners and the owning process's working directory:

```sh
ss -ltnp
lsof -i :<port>
readlink /proc/<pid>/cwd
```

Check out the branch. If it is already checked out in another worktree, use
`git checkout --detach <sha>` instead of disturbing that worktree.

Compare local configuration with deployed configuration for the target backend:
environment flags, feature toggles, and authentication modes. Local environment
files can lag behind manifests. When the same account works in production but
local requests return 401 or 403, investigate configuration before assuming a
permissions problem. Decode tokens only as needed, without exposing credentials.

If Docker reports permission denied despite `docker` group membership, the session
may predate that membership. Try `sg docker -c '…'` or passwordless
`sudo -n docker …` where available.

Warm every storyboard route before recording. Development servers often compile
on first visit; wait for each route to settle.

## Explore without recording

Write small throwaway Playwright scripts to log in, visit each scene, take
screenshots, and inspect selectors, available records, button states, and error
toasts. Look at the screenshots. Discover required selections and unavailable
states before a recording run.

Save login state with `context.storageState({ path })` and reuse it so the recording
does not need to show authentication. Use existing gitignored E2E environment
files for credentials, read by scripts at runtime.

When a step fails, capture the error text, network status codes, and a screenshot.
Diagnose before retrying, especially when submission could create duplicate data.
