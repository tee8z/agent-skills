## Design and abstraction

Generated from the [canonical section](../rust-backend-style.md#design-and-abstraction); edit that source and regenerate.

Start with a concrete type and an inherent `impl`. Use the smallest structure
that expresses the production behavior. Keep authorization, operation order,
state changes, and failure handling visible to the reader.

| Need | Preferred starting point |
| --- | --- |
| Behavior on one domain value | Concrete type with inherent methods |
| A known set of alternatives | Enum with an exhaustive match |
| Replacement of one operation | Function parameter or closure |
| A real external/store substitution boundary | A narrowly scoped trait, if concrete alternatives do not suffice |
| Behavior shared by a current common algorithm | A trait expressing that actual contract |
| Rust or framework interoperability | The applicable standard or framework trait |

Explain a new project trait's production purpose. Hypothetical reuse and easier
mocking do not establish that purpose. Prefer an existing abstraction when its
semantics fit. Do not add a generic repository layer, service locator, factory,
or parallel endpoint without a current need.

Pass required dependencies through constructors or the existing application
state. A component that cannot operate without a dependency should require it
when constructed. Do not create a partially configured component that fails
later during normal use.

Extract repeated mechanics when doing so clarifies the caller. Keep the business
decision in its owning service or domain. An extraction should reduce the number
of concepts a reader must track. Avoid fragmenting one clear operation into
single-use helpers solely to shorten functions or satisfy a metric.

Put predicates and operations on the type that owns their knowledge. Callers
should not repeatedly inspect nested fields or reproduce the same enum match.
Keep an independent helper at module scope when it neither uses nor constructs
the surrounding type.

Extend existing operations with compatible defaults when practical. If a new
boundary is required, explain its ownership, callers, and failure contract.
