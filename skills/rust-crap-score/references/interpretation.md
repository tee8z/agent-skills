# Interpret Rust CRAP reports

```text
CRAP = C² × (1 − p)³ + C
C = Knots McCabe cyclomatic complexity
p = covered instrumented lines / instrumented lines in the function
```

This measures line coverage, not branch coverage or correct assertions. Duplicate
compilation contexts merge by canonical source path and line; a line is covered
if any context executes it. Nested function spans are excluded from the enclosing
function's coverage calculation.

| Complexity | Line coverage | Score | Bundled budget |
| ---: | ---: | ---: | --- |
| 4 | 0% | 20 | Fails |
| 10 | 50% | 22.5 | Fails |
| 10 | 80% | 10.8 | Passes |
| 20 | 100% | 20 | Fails |

Every measured function must score strictly below 20, including build and test
functions. At full coverage, score equals complexity; complexity 20 cannot pass
through coverage alone. Preserve a repository wrapper's own acceptance policy
when that wrapper defines the required measurement.

## Unmeasured functions and scope labels

`status: zero_instrumented_lines` with a null score means unmeasured, not zero-risk
or fully covered. Investigate conditional compilation, macros, unsupported targets,
and coverage exclusions. All-unmeasured input fails rather than reporting success.

Production/build/test labels use file paths, test attributes, and conventional
inline test-module placement. They are presentation heuristics, not a Rust parser:
code after the first inline test module can be labeled as test code. The budget
still applies to every measured scope.

## Exit status and remediation

| Exit | Meaning |
| --- | --- |
| `0` | Some functions measured; all measured scores below 20. Inspect unmeasured functions separately. |
| `1` | Fresh report written with at least one score of 20 or higher. |
| Other nonzero, normally `2` | Collection, input, environment, or report failure; inspect stderr. Never present stale artifacts as a new result. |

Inspect high-scoring functions and callers. Test missing behavior: rejection,
bounds, transitions, and recovery. Simplify unnecessary branches or separate
responsibilities when that improves design. Preserve domain rules and existing
regression coverage. Avoid line-hit tests, arbitrary helper splits, exclusions,
or weaker assertions added to lower a number. CRAP complements review and required
checks; this skill does not impose a new CI gate on every repository.

## Calculator maintenance and upstream documentation

Run isolated regression checks when changing the bundled calculator:

```sh
python3 "$CRAP_SKILL_DIR/scripts/test_crap_report.py"
```

Primary documentation: [cargo-llvm-cov 0.8.5](https://github.com/taiki-e/cargo-llvm-cov/tree/v0.8.5)
and [Knots 1.16.0](https://docs.rs/crate/knots/1.16.0).
