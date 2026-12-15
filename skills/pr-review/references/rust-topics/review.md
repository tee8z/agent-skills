## Before requesting human review

Generated from the [canonical section](../rust-backend-style.md#before-requesting-human-review); edit that source and regenerate.

Review the actual diff against its intended base. Trace changed behavior through
its caller, state, storage, and consumer boundaries. Use this checklist as an
internal completion check, not boilerplate to paste into every PR.

- [ ] The change belongs to the correct domain and extends existing mechanisms
      where appropriate. New abstractions have a current production purpose.
- [ ] Types express valid states. Ownership, visibility, imports, and conversions
      follow the active rules. No incidental accessor, clone, or layer obscures intent.
- [ ] Validation and typed failures preserve authorization and failure distinctions.
      Missing evidence cannot silently broaden access or report success.
- [ ] Relevant wire, storage, event, signature, migration, and rollout contracts
      remain compatible, or the change explicitly addresses the transition.
- [ ] Retried and cancelled work has a defined outcome. External uncertainty,
      duplicate delivery, and restart recovery are handled where applicable.
- [ ] Work, memory, queries, waits, and shutdown are bounded at the relevant
      ownership boundaries. Secret handling and observability are safe.
- [ ] Tests prove the changed behavior and important failure cases. Existing
      assertions remain meaningful. Required checks ran, or the limitation is explicit.
- [ ] The documentation and generated artifacts match the implemented behavior.
      The diff contains no accidental debug code or unrelated cleanup.
- [ ] Exceptions explain the production need, simpler alternatives considered,
      and validation. Where a quality guide has a Review exceptions section,
      explain each addition it lists, such as traits, accessors, unsafe blocks,
      lint exceptions, dependencies, and public items.
- [ ] The PR explains the concrete problem, resulting behavior, validation, and
      material limits. It links dependencies and rollout/recovery order when needed.
      Use `ste-system-docs` for the description. Prefer a small diagram or table
      over lengthy prose when explaining flows, state transitions, or dependencies;
      keep simple changes brief and every visual faithful to the implementation.

During agent review, report a concrete finding with its location, consequence,
applicable rule, and a useful correction. Distinguish a contract violation from
a contextual preference. An old unresolved question or an unmerged experiment
does not create a new blocker. Resolve applicable findings before declaring the
change ready, and state any remaining limitation honestly.

Also follow `pr-review`: incomplete work stays draft. Completed implementation
and validation make it ready for machine review. Request human review only after
verifying that the repository's automated review (for example, CodeRabbit)
approved the current revision. This guide does not authorize merging or deployment.
