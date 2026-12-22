# TypeScript Capability Boundaries (`Live R -> Test R`)

## Choosing the Interface Shape

- **Prefer plain `readonly` capability interfaces and factory functions** over heavy DI frameworks, class inheritance, or global module mocking (`vi.mock` / `jest.mock` of ambient imports).
- Pass a compact `deps` / `env` object (`R`) into pure service functions or factory constructors (`createSyncService(deps)`).
- Return discriminated unions (`{ ok: true; ... } | { ok: false; kind: "retryable" | "permanent" | "uncertain"; ... }`) or typed `Effect<A, E, R>` values when the codebase already uses Effect-TS.

## Canonical Pattern

```ts
export interface Clock {
  readonly nowMs: () => number;
  readonly sleep: (ms: number, signal?: AbortSignal) => Promise<void>;
}

export type FetchResult =
  | { readonly ok: true; readonly status: number; readonly body: string }
  | { readonly ok: false; readonly kind: "timeout" | "network"; readonly message: string };

export interface ApiClient {
  readonly fetchJson: (path: string, signal?: AbortSignal) => Promise<FetchResult>;
}

export interface SyncEnv {
  readonly clock: Clock;
  readonly api: ApiClient;
}

export async function syncWithRetry(env: SyncEnv, path: string, signal?: AbortSignal) {
  let attempt = 0;
  while (true) {
    const res = await env.api.fetchJson(path, signal);
    if (res.ok || res.kind !== "timeout" || attempt >= 2) return res;
    attempt += 1;
    await env.clock.sleep(100 * 2 ** (attempt - 1), signal);
  }
}
```

## Building `Test R`

- Construct a deterministic `TestEnv` helper beside the domain module (e.g., `makeFakeClock(startMs)` where `sleep` records requested delays and advances virtual time immediately, plus an in-memory `FakeApiClient` with scripted outcomes and state inspection).
- Forward `AbortSignal` through both `Live` and `Test` implementations so cancellation paths are tested without wall-clock waits.
- Keep `Live` and `Test` sharing the exact TypeScript result and error types—never cast fake responses with `as any`.
- In React / frontend code, inject capabilities at the hook/controller or context boundary rather than importing global `fetch` or `Date.now()` deep inside state reducers.

## What Still Needs Real `Live R` Tests

- **API/HTTP adapters:** test against a local loopback HTTP server (Node `http.createServer` on port `0`) to catch serialization, header, redirect, and abort behavior.
- **UI rendering & interaction:** test real components and full flows with Playwright / headless Chromium (checking DOM layout, focus management, keyboard navigation, and accessibility).
- **Build/type checks:** run `tsc --noEmit` across both production code and `Test R` factories so type drift fails compile-time checks immediately.
