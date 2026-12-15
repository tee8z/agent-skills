## Numeric conversions and units

Generated from the [canonical section](../rust-backend-style.md#numeric-conversions-and-units); edit that source and regenerate.

Use typed, unit-aware numeric newtypes when mixing units or scales could cause
bugs. Preserve unit identity alongside quantity. Prefer integer base units (such
as milliseconds, bytes, basis points, or smallest discrete units) over
floating-point numbers for exact quantities, rates, and limits.

Keep raw integers at wire or database boundaries and name their units explicitly.
Use checked conversions (`try_from`, `try_into`) and reject overflow. An existing
convenience constructor does not prove that all inputs to it are safe.

Use unit-aware checked arithmetic (`checked_add`, `checked_sub`, `checked_mul`).
Verify matching units before comparison or subtraction. Represent underflow as an
explicit domain outcome. Widen intermediate arithmetic where required, then check
the final narrowing conversion.

State and test rounding direction. Use consistent arithmetic when splitting a
total across parts. Keep rate or ratio precision consistent with database scale.
Sum underlying base values before converting for display.

Test zero, one-unit transitions, rounding boundaries, unit mismatches, and
maximum supported values. Preserve stored quantities during retries rather than
recalculating them from changed configuration.
