# Collect Rust CRAP measurements

Use the repository's maintained wrapper when it defines the required measurement.
These instructions cover the bundled runner. It adapts the
`crap-report.sh` script
also used locally in `maincopy`, preserving the formula, pins, report formats,
and strict budget while adding repository and source-root selection.

## Prepare tools

Check existing tools and prefer the repository's managed environment. Live
collection needs Bash, common Unix utilities, Python 3, a Rust toolchain with LLVM
coverage tools, `cargo-llvm-cov 0.8.5`, and `knots 1.16.0`. Different tool versions
are rejected. For a local installation:

```sh
cargo install cargo-llvm-cov --version 0.8.5 --locked --root .work/crap-tools
cargo install knots --version 1.16.0 --locked --root .work/crap-tools
export PATH="$PWD/.work/crap-tools/bin:$PATH"
```

For rustup, use `rustup component add llvm-tools-preview`. For Nix or another
managed toolchain, use its equivalent. Run in the project's development environment
so native libraries, toolchains, and disposable test databases match normal tests.

The live run uses locked, offline dependency resolution. If the cache is incomplete,
run `cargo fetch --locked` in the target workspace. Retain `Cargo.lock`; do not
update dependencies merely to produce a report.

If the repository cannot test all features together, use its measurement procedure
or explicitly documented saved inputs. Do not silently alter features, skip failing
tests, or lower the acceptance budget.

## Custom scope and output

Resolve `CRAP_SKILL_DIR` to the installed directory containing `SKILL.md`. Set
`KNOTS_BIN` if Knots is outside `PATH`; relative values resolve from the target
root during live collection.

```sh
CRAP_SKILL_DIR=/absolute/path/to/installed/rust-crap-score
KNOTS_BIN=/absolute/path/to/knots \
  bash "$CRAP_SKILL_DIR/scripts/crap-report.sh" \
    --root /path/to/rust-workspace \
    --source services --source libraries --source build.rs \
    --output-dir target/crap-current
```

Explicit sources replace the defaults and must exist inside the selected root.
They change complexity/report scope, not the whole-workspace Cargo test run.
Verify intended members are covered; do not describe focused results as a whole
project assessment. Paths containing tabs/newlines and symlinked source files are
unsupported. Output must stay below the root's `target/` (default `target/crap`).

| Artifact | Purpose |
| --- | --- |
| `crap.md` | Summary and highest production, build, and test scores |
| `crap.json` | Every function, score, measurement status, and metadata |
| `coverage.lcov` | Raw LLVM line coverage for reproducibility |
| `complexity.json` | Raw Knots function spans and McCabe complexity |

Keep separate output directories for revisions. Compare identical tool versions,
features, source roots, and test scope. Markdown is truncated to top scores;
inspect JSON for the complete result.

## Recalculate saved inputs

Use saved inputs to recalculate without Rust tools or another test run:

```sh
bash "$CRAP_SKILL_DIR/scripts/crap-report.sh" \
  --root /path/to/the/same-checkout \
  --input-dir target/crap-current --output-dir target/crap-recalculated
```

Source files and line numbers must match the collection revision at the same
checkout path. Saved inputs do not prove current test success or tool versions.
Reports identify saved inputs and leave live-tool metadata unset. `--source`
cannot change their scope. Recollect after source changes or moving the checkout.
