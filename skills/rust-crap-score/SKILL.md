---
name: rust-crap-score
description: Measure and explain Rust CRAP (Change Risk Anti-Patterns) scores. Use for requested reports, untested complexity investigations, or repository-required CRAP checks.
---

# Rust CRAP score

Prefer the repository's maintained CRAP wrapper when it defines the measurement.
Otherwise use this skill's [report script](scripts/crap-report.sh) in place;
do not copy it into the target repository or introduce a universal CI gate.

## Collect

Establish the revision/worktree state, source layout, feature compatibility, and
test prerequisites. Use the project's development environment and disposable
test databases. Live collection needs Bash, Python 3, LLVM coverage support,
`cargo-llvm-cov 0.8.5`, and `knots 1.16.0`. For missing tools or cached dependencies,
read [setup](references/collection.md#prepare-tools).

The live runner tests the **whole workspace**, all targets and features, locked
and offline, including build-script coverage. Complexity defaults to existing
`src`, `crates`, `tests`, `examples`, `benches`, and `build.rs`. Verify these cover
the intended members; repeated `--source` overrides change report scope, never
test scope. Do not silently drop failing tests/features or weaken the budget.

Resolve this installed skill's directory, then run:

```sh
CRAP_SKILL_DIR=/absolute/path/to/installed/rust-crap-score
bash "$CRAP_SKILL_DIR/scripts/crap-report.sh" --root /path/to/rust-workspace
```

Read [collection options](references/collection.md#custom-scope-and-output) for
custom roots/output, or [saved inputs](references/collection.md#recalculate-saved-inputs)
before replaying measurements. Replays do not verify current tests or live-tool
versions; source changes or a moved checkout require recollection.

## Interpret and act

`CRAP = C² × (1 − p)³ + C`: McCabe complexity `C` and covered instrumented-line
fraction `p`. Line coverage does not prove branch coverage or assertion quality.

Every measured function, including build/tests, must score **strictly below 20**.
At full coverage the score equals complexity. Zero-instrumented functions have
null scores: inspect them as unmeasured. All-unmeasured input fails.

- Exit `0`: some functions measured; all measured scores pass.
- Exit `1`: report written with score violations.
- Other nonzero, normally `2`: collection/input/environment/report failure.
  Read stderr; an older report is not a fresh result.

Use `crap.json` for all functions and metadata; `crap.md` shows the highest scores.
Read [interpretation details](references/interpretation.md) for examples, merged
coverage contexts, nested functions, scope-label limitations, or calculator checks.

Inspect high scorers and callers. Add meaningful failure/recovery tests or simplify
unnecessary branching while preserving domain rules and regression assertions.
Avoid line-hit tests, arbitrary helper splits, exclusions, or weakened assertions.

Report revision/worktree, exact invocation, scope, artifact paths, relevant high
scores, violations, and unmeasured count. Separate baseline debt from new changes,
and score violations from test or setup failures. Compare revisions using distinct
output directories with identical tool versions, features, roots, and test scope.
