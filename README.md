# Agent skills

Reusable skills for Claude Code, Codex, Antigravity, OpenCode, and [Order Up](https://github.com/tee8z/order-up) agents. Each skill lives in its own
`skills/<name>/` directory, so new skills can be added without changing the
installation commands.

## Install

Use the [skills CLI](https://github.com/vercel-labs/skills):

List the available skills:

```sh
npx skills add tee8z/agent-skills --list
```

Install all skills globally for Codex, Claude Code, Antigravity, and OpenCode:

```sh
npx skills add tee8z/agent-skills --global --skill '*' --agent codex --agent claude-code --agent antigravity-cli --agent opencode --yes
```

Install one skill globally for Codex, Claude Code, Antigravity, and OpenCode:

```sh
npx skills add tee8z/agent-skills --global --skill ui-ux-pro-max --agent codex --agent claude-code --agent antigravity-cli --agent opencode --yes
```

Omit `--global` to install into the current project, or omit the `--agent`
options to choose agents interactively. To inspect a local checkout, run
`npx skills add . --list` from the repository root.

## Skills

| Skill | Purpose |
| --- | --- |
| [`git-commit-policy`](skills/git-commit-policy/SKILL.md) | Create focused, signed commits using Conventional Commits. |
| [`commit-history`](skills/commit-history/SKILL.md) | Keep history linear with one commit per feature PR, safe force-pushes, and squash or rebase merges. |
| [`upstream-fork-sync`](skills/upstream-fork-sync/SKILL.md) | Bring upstream releases into a fork through merge-commit sync PRs, then restack open PRs. |
| [`github-stacked-prs`](skills/github-stacked-prs/SKILL.md) | Create and maintain dependent GitHub PR stacks with reviewable layers and verified remote state. |
| [`pr-review`](skills/pr-review/SKILL.md) | Manage draft, automated review, and human review readiness for PRs. |
| [`mine-eval-candidates`](skills/mine-eval-candidates/SKILL.md) | Mine merged pull requests and Order Up/Paseo agent traces into a ranked candidate pool for pinned-SHA eval and benchmark authoring. |
| [`dependency-updates`](skills/dependency-updates/SKILL.md) | Decide when to merge Dependabot PRs, enforce it in `dependabot.yml`, and recommend which open PRs are ready. |
| [`rust-backend-engineering`](skills/rust-backend-engineering/SKILL.md) | Build Rust backend services, libraries, and CLIs with consistent types, error handling, persistence, concurrency, and tests. |
| [`capability-boundaries`](skills/capability-boundaries/SKILL.md) | Isolate non-deterministic and I/O side effects behind narrow injectable capability boundaries (`Live R -> Test R`) across Rust, TypeScript, Python, and Go. |
| [`rust-crap-score`](skills/rust-crap-score/SKILL.md) | Measure Rust CRAP scores from coverage and complexity, then identify meaningful tests and simplifications. |
| [`security-audit`](skills/security-audit/SKILL.md) | Audit a codebase for security vulnerabilities and report verified, machine-readable findings. Vendored from [Cloudflare](skills/security-audit/UPSTREAM.md). |
| [`ste-system-docs`](skills/ste-system-docs/SKILL.md) | Write clear technical documentation, runbooks, and troubleshooting guides using STE-informed prose and faithful visuals. |
| [`ui-ux-pro-max`](skills/ui-ux-pro-max/SKILL.md) | Design, review, and refine UI/UX systems, tokens, accessibility, and interactions with a local searchable catalog and custom-CSS guidance. Vendored from [Next Level Builder](skills/ui-ux-pro-max/UPSTREAM.md). |
| [`via-integrations`](skills/via-integrations/SKILL.md) | Access Linear issues and projects through the configured [`via`](https://github.com/tee8z/via) CLI. |
| [`walkthrough-video`](skills/walkthrough-video/SKILL.md) | Record and narrate a working application walkthrough for a PR, branch, or commit range. |
| [`cli-demo-video`](skills/cli-demo-video/SKILL.md) | Record a short, polished terminal demo of a CLI flow with VHS, an eased zoom, and optional original music. |

Skill entrypoints contain essential rules and links to task-specific detail.
Load only the references needed for the current operation.

The compact [Rust style checklist](skills/rust-backend-engineering/references/rust-backend-style-checklist.md)
routes routine work to individual [topic files](skills/rust-backend-engineering/references/rust-topics/)
extracted from the comprehensive [style guide](skills/rust-backend-engineering/references/rust-backend-style.md).

## Optional tools

Some skills call external CLI tools when used:

- `walkthrough-video` and `cli-demo-video`: `vhs`, `ffmpeg`, `ttyd`, `chromium`, `piper-tts` (via `PIPER`), and Playwright browsers (via `PLAYWRIGHT_BROWSERS_PATH`).
- `rust-crap-score`: `lcov`, `cargo-llvm-cov`, and `knots` 1.16.0.
- `rust-backend-engineering`: `cargo-machete` (optional dependency cleanup).
- `ui-ux-pro-max`: `python3` (standard library only; pairs optionally with the `lukew` MCP server at `https://www.lukew.com/mcp`).

## License

MIT — see [LICENSE](LICENSE). `skills/security-audit` is vendored from Cloudflare under its own MIT [LICENSE](skills/security-audit/LICENSE) (see [UPSTREAM.md](skills/security-audit/UPSTREAM.md)), and `skills/ui-ux-pro-max` is vendored from Next Level Builder under its own MIT [LICENSE](skills/ui-ux-pro-max/LICENSE) (see [UPSTREAM.md](skills/ui-ux-pro-max/UPSTREAM.md)).
