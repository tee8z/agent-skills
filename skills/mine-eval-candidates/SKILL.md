---
name: mine-eval-candidates
description: Mine merged pull requests and Order Up/Paseo agent traces into a screened, tier-labelled candidate pool for pinned-SHA benchmark and eval authoring. Use when building or expanding an eval suite and you need a ranked pool of real historical work for a human engineer to select from.
---

# Mine eval candidates

Produce `candidates.json` and `candidates.md`: merged pull requests in a time window, tagged as agent-authored or human-authored, screened against hard exclusions, classified by area, kind, and prior difficulty tier, and ranked within each tier.

This skill builds a pool for a human engineer to choose from. **Never pick the final eval set automatically.** After the engineer chooses 10–20 tasks, run **Stage 2** to enrich only the selected PRs with Order Up database / Paseo trace context and draft pinned-SHA task manifests.

Adapted from Ben Holmes's (`@BHolmesDev`) `mine-eval-candidates` workflow for Order Up and multi-repo software factories.

## Inputs

| Input | Default / Notes |
| --- | --- |
| `SOURCE_REPO` | Target GitHub repository (`<owner>/<repo>`) |
| `SUITE` | Target benchmark suite slug (e.g. `order-up-core`) |
| `SINCE` | 60 days ago (ISO date `YYYY-MM-DD`); widen or narrow based on merge volume |
| `AGENT_AUTHORS` | Bot account(s) and/or branch prefixes used by coding agents (e.g. `order-up/`, `agent/`, `feat/`, `fix/` correlated with Order Up PR footers or `ORDER_UP_DB`) |
| `ORDER_UP_DB` | Optional local Order Up SQLite path (read-only) to attach retry, human-steer, and post-merge `review_escapes` flags |
| `OUT_DIR` | `~/.eval-sets/<suite>/`, strictly **outside** the repository. Never commit candidate pools to Git |
| `TARGET_MIX` | Optional target counts per tier (`easy`, `medium`, `hard`), per focus area, and visual tasks; used only to report coverage gaps |

Ask for `SUITE` and `SOURCE_REPO` if not given. Derive all other defaults.

## Stage 1: Mine and rank candidate PRs

### 1. Enumerate merged PRs

GitHub search caps at 1,000 results per query, so page by week:

```bash
gh pr list --repo "$SOURCE_REPO" --state merged --limit 1000 \
  --search "merged:$WEEK_START..$WEEK_END -author:app/dependabot -author:app/renovate" \
  --json number,url,title,author,mergedAt,baseRefOid,mergeCommit,headRefName,additions,deletions,changedFiles,labels,body
```

For each PR that survives cheap title/size/body screening, fetch touched file paths:

```bash
gh pr view "$NUMBER" --repo "$SOURCE_REPO" --json files --jq '[.files[].path]'
```

### 2. Mark agent-authored PRs

Set `agent_authored: true` when any of the following holds:
- Author matches `AGENT_AUTHORS`
- Head branch uses an agent prefix (e.g. `order-up/`, `agent/`, `factory/`)
- PR body includes an Order Up provenance marker or matches a completed run in `ORDER_UP_DB`

Do **not** dump full agent transcripts during Stage 1. Set `agent_task: null` (or the Order Up `run_id` if already known from a single SQLite lookup) and resolve full conversation traces only in Stage 2 for the human-selected shortlist.

An agent-authored PR proves the task is agent-solvable; a human-authored PR does not (which makes human PRs strong candidates for the `hard` tier).

### 3. Screen

Hard exclusions set `excluded: <reason>` and skip further classification:

- Revert, cherry-pick, release/version bump, or upstream sync merge-back PRs
- Files only under `specs/`, `docs/`, `*.md`, `.agents/`, `.agent/`
- Touches infrastructure-as-code with live secrets, credentials, key material, or protected host policy (aligned with Order Up's `DEFAULT_AUTO_MERGE_EXCLUDE_PATHS`)
- Generated-only diffs (`*.gen.go`, `*.generated.ts`, lockfiles like `Cargo.lock`/`flake.lock`/`package-lock.json` alone)
- CI/workflow-only changes under `.github/`
- Body or linked issue shows verification required an external live system (staging DB, cloud console, live customer/OAuth account)
- More than 2,000 changed lines (too large to evaluate cleanly as a single task)

Soft flags go in `flags: []` and remain in the pool:

- `no-tests`: no test file changed
- `thin-description`: body under 30 words and no linked issue
- `visual`: UI change whose correctness requires a rendered browser/screen check
- `prod-config`: touches production configuration or feature-flag defaults
- `multi-repo`: body links a companion PR in another repository
- `external-context`: body references a private chat/meeting and the PR is not agent-authored
- `had-retries`: (when `ORDER_UP_DB` is queried) Order Up needed >1 verification attempt
- `had-human-steer`: (when `ORDER_UP_DB` is queried) Order Up recorded `needs_you`, an owner call, or an order amendment
- `review-escape`: (when `ORDER_UP_DB` is queried) post-merge `review_escapes` recorded an `owner`, `ci`, `revert`, or `followup` signal

### 4. Classify

**Areas** from touched paths (adapt buckets to the target repo; spanning two or more core implementation areas marks `full-stack` or `cross-layer`):

Default Order Up / Rust-service buckets:
- `controller`: `crates/*controller*/`, orchestration, workers, pipelines
- `core-db`: `crates/*core*/`, `crates/*db*/`, SQLite/Postgres queries
- `data-migration`: `migrations/`, `db/migrations/`, `prisma/migrations/`
- `verifier-gate`: `crates/*verifier*/`, `crates/*gate*/`, sandboxing
- `server-ui`: `crates/*server*/`, `plugin/`, `web/`, `client/`, `app/`, `ui/`
- `nix-infra`: `flake.nix`, `nix/`, `modules/` (non-secret build/packaging modules)
- `tooling`: `scripts/`, `Makefile`, `justfile`, linter configs

**Kind** from the PR title first, then the first paragraph of the body (never from keywords deeper in the body): one of `feature`, `bugfix`, `refactor`, `tests` (tests-only diffs), `perf`.

**Tier prior** from size and structure only (a sorting aid, not the final difficulty rating):
- `easy`: at most 3 files, at most 100 changed lines, one area, no migration or codegen step
- `hard`: two or more core areas (e.g. backend/controller + frontend/UI + migration), or >400 changed lines, or `multi-repo`, or `review-escape`
- `medium`: everything else

Apply one adjustment:
- Downgrade `hard` to `medium` when agent-authored, single-area, no `review-escape`, and under 800 changed lines.
- Upgrade `easy` to `medium` when the first paragraph describes a non-obvious root cause or race condition.

### 5. Rank within each tier

Score every non-excluded candidate and sort descending within each tier (break ties by `merged_at` descending):

- `+3` `agent_authored` for `easy` and `medium` tiers; `+3` human-authored for `hard` tier
- `+2` `tests_changed` when `kind` is `bugfix` or touches logic (ignore tests for copy/label/config-only diffs)
- `+2` body has a substantive first paragraph (states the problem, not a bare link or one-liner)
- `+2` `had-retries`, `had-human-steer`, or `review-escape` on `medium`/`hard` tiers (high-signal real-world difficulty)
- `+1` size in the tier's sweet spot (`easy`: 20–80 lines, `medium`: 100–300 lines, `hard`: 400–1,200 lines)
- `-2` per penalty flag among `prod-config`, `external-context`, `thin-description`
- `visual` has no penalty or bonus; report it so the engineer can hit any visual count in `TARGET_MIX`

### 6. Write Stage 1 outputs

Write both files to `OUT_DIR` (outside the repo):

1. `OUT_DIR/candidates.json`: `{"candidates": [...], "excluded": [{"pr", "title", "reason"}]}`, sorted by tier then rank:

```json
{
  "pr": "https://github.com/owner/repo/pull/412",
  "title": "Add date-range filter to audit log export",
  "merged_at": "2026-09-03",
  "author": "agent-bot",
  "base_sha": "<40-char baseRefOid>",
  "merge_sha": "<40-char mergeCommit.oid>",
  "size": {"files": 4, "additions": 120, "deletions": 10},
  "areas": ["controller", "server-ui"],
  "kind": "feature",
  "tier_prior": "medium",
  "rank_score": 8,
  "agent_authored": true,
  "agent_task": null,
  "tests_changed": true,
  "flags": ["had-retries"],
  "problem": "Audit log exports always dump the full history because callers cannot filter by date range."
}
```

Write `problem` as one original, plain-language sentence describing the user-visible symptom or need for the top 25 candidates in each tier (never copy truncated fragments or rephrase the PR title verbatim).

2. `OUT_DIR/candidates.md`:
   - For each tier (`easy`, `medium`, `hard`): top 25 rows (`PR`, `Areas`, `Kind`, `Size`, `Author`, `Flags`, `Problem`). Do not dump the entire pool into Markdown.
   - Pool-wide counts per tier, per area, and visual count per tier.
   - Gap note against `TARGET_MIX` (if provided).
   - Excluded total and top 5 exclusion reasons.

Stop after Stage 1 and report the counts per tier and area. Wait for the human engineer to select the target PRs.

---

## Stage 2: Draft pinned-SHA tasks from selected PRs + traces

Run Stage 2 **only** for the 10–20 PRs selected by the human engineer.

1. **Gather sanitized trace context** (never copy secrets, private customer data, or raw transcripts into task files):
   - Linked issue or PR description.
   - If the PR came from an Order Up run, read sanitized run metadata from `ORDER_UP_DB` (original instructions, retry failure stages, reviewer findings, `needs_owner` questions/answers, and any `review_escapes`).
   - If a Paseo or local agent session transcript exists for that PR, extract the initial prompt and any mid-session human steers so the single-shot eval prompt captures real constraints without leaking the implementation diff.
2. **Verify exact `base_sha`**: confirm `git rev-parse --verify <base_sha>^{commit}` exists in the local repository mirror and precedes the PR's changes.
3. **Draft `benchmarks/<suite>/tasks/<slug>.yaml`** (Order Up schema `version: 1`):
   - `slug`, `title`, `difficulty` (`easy | medium | hard`), `areas`, `kind`, `source_pr`, optional `source_run_id`
   - `starting_refs: { base: <40-char lowercase hex> }`
   - `instructions`: self-contained single-shot prompt stating the problem and constraints (folding in essential human steers without giving away the exact code diff)
   - `success_criteria`: concrete observable outcomes
   - `rubric`: 2–5 weighted criteria (`id`, `description`, `weight`) for optional LLM-as-a-judge grading (`defaults.judge` in `suite.yaml`)
4. **Validate before committing**:
   ```bash
   order-up benchmark validate "benchmarks/$SUITE" --repo "$LOCAL_REPO"
   order-up benchmark run "benchmarks/$SUITE" --repo "$LOCAL_REPO" --dry-run
   ```
