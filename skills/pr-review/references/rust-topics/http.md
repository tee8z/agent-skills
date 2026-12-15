## HTTP contracts and authorization

Generated from the [canonical section](../rust-backend-style.md#http-contracts-and-authorization); edit that source and regenerate.

Treat request/response shapes, status codes, errors, omitted-field defaults,
pagination, and permissions as compatibility boundaries. Inspect affected
frontend, CLI, and service callers before changing them.

For new wire contracts, follow the repository's documented conventions, such as
snake_case fields and enum values, UUID identifiers, and RFC 3339 timestamps. Use
a type such as `time::OffsetDateTime` for wall-clock values and `Instant` for
elapsed time.

For API changes, read the repository's API guide and error contract where present:

- Use the project's extractors and domain error mapping.
- Require the authorization check appropriate to the operation. Authentication
  alone does not authorize a tenant or resource action.
- Keep authenticated principal, tenant/organization, scope, resource, and client
  identities distinct. Verify what each extractor carries rather than assuming
  a permission extractor holds the tenant ID.
- Scope lookups and referenced resources to the authorized tenant and scope.
  Apply consistent not-found or forbidden behavior for cross-scope references.
- Intersect requested scope filters with permitted scopes. A denied empty set
  must never become the store's representation of unrestricted access.
- Keep permission grants independent unless an implication is explicitly
  documented; do not invent implicit grant escalations.
- Validate write DTOs before side effects. Use `deny_unknown_fields` where the
  repository's API contract requires it, accounting for compatibility on existing DTOs.
- Distinguish absent, explicit `null`, and supplied PATCH values.
- Preserve old pagination contracts. Bound page sizes and use stable, opaque
  cursors for new lists.
- Return acceptance only after the command is durably written. Explain eventual
  visibility and completion separately from HTTP acceptance.

Update OpenAPI and error schemas with runtime changes. Verify route registration,
document registration, statuses, visibility tags, and operation IDs. Public/private
documentation tags do not grant access. Check affected generated CLI contracts.

For auth changes, trace the validated identity and scope through issuance,
storage, refresh, revocation, claims, and downstream enforcement. A public client
ID identifies a client; it does not authenticate it. Preserve allowed and denied
paths for user tokens and API keys, including partial flows.

Preserve account-enumeration resistance in public signup and recovery responses.
Tighter validation for newly stored email addresses must not prevent existing
accounts from signing in or recovering access. Test a valid principal with the
wrong audience, client, or scope so fixtures reach the intended authorization
check.

Use rate limits at the boundary that can enforce the required scope across
replicas. Define proxy trust before using forwarded addresses for authorization
or abuse controls. Test missing and spoofed forwarding information.
