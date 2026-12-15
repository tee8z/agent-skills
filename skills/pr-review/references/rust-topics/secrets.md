## Secrets and observability

Generated from the [canonical section](../rust-backend-style.md#secrets-and-observability); edit that source and regenerate.

Use dedicated secret types and short plaintext lifetimes. When settings can be
logged, use `SecretString` or the project's equivalent for secrets in them. Borrow exposed
secrets only for the required operation and avoid unnecessary copies.

Use the project's secret wrappers or zeroizing buffers for owned key material.
Zeroization and redaction solve different problems. A zeroizing buffer does not
automatically make its debug representation safe. Ordinary `clear` does not
securely erase memory. Account for error and cancellation paths.

Do not derive ordinary `Debug` or unrestricted serialization on plaintext secret
containers. Keep tokens, credentials, and full configuration out of logs, error
messages, command arguments, and committed values. Document unavoidable
library-owned copies when they affect the change.

For CLI credentials, preserve existing native-store defaults and any explicit
file-store opt-in. Keep private files owner-only and replace them atomically
through the existing helpers. Keep credentials for different products or account
types separate. Refresh, exchange, and revoke credentials only at the recorded
authentication origin.

Set outbound HTTP timeouts. Follow the caller's redirect and retry policy.
Disable redirects on token/OAuth clients. For customer URLs, enforce destination
restrictions where connections occur, including redirects and DNS changes.
Checking for HTTPS alone does not prevent access to internal services.

Use safe Rust by default. Explain each required `unsafe` block with a preceding
`SAFETY:` comment. Cover validity, ownership, lifetime, and release as applicable.
Wrap owned external resources in a small safe interface with reliable cleanup.

In services, instrument with `skip_all` and explicitly selected safe fields.
Use the established error macro where the guide requires span error status.
Give metrics bounded labels; IDs, raw paths, and stream names do not belong in
labels. Follow metric naming and operator alert/dashboard conventions.
