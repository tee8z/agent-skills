## Repository validation

Generated from the [canonical section](../rust-backend-style.md#repository-validation); edit that source and regenerate.

Check the target revision's scripts, `justfile`/`Makefile`, and CI configuration
before choosing commands. Report what actually ran and which boundaries remain
unverified.

### Focused checks while editing

Run targeted checks for the crates you touched before running full workspace
suites:

```sh
cargo check -p <package> --all-targets
cargo test -p <package>
```

### Standard Rust workspace baseline

When the repository does not define its own wrapper script, a typical baseline
gate is:

```sh
cargo fmt --all --check
cargo clippy --workspace --locked --all-targets -- -D warnings
cargo test --workspace --locked
```

Add optional checks only when the repository uses them (for example
`cargo machete --with-metadata`, `cargo deny`, `cargo nextest`, or SQLx offline
query verification against a disposable migrated database).

### Match CI scope and disclose gaps

Compare local commands against CI. A CI Clippy run may enable `--all-features`
while local runs use default features, and `cargo nextest` does not run doctests.
Add focused feature, CLI, or doctest checks when those paths change. Do not claim
that audit, coverage, fuzzing, or complexity checks passed unless they actually
ran.

When a repository tracks Change Risk Anti-Patterns (CRAP) scores, use its
maintained wrapper or the optional `rust-crap-score` skill. Meaningful tests and
simpler behavior are the remedies; line-hit tests are not.

For documentation-only changes, verify claims, commands, and links. Formatting or
compilation alone does not prove a runtime contract.
