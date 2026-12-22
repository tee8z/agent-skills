# Rust Capability Boundaries (`Live R -> Test R`)

## Choosing the Trait Shape

- **Prefer static dispatch (`C: Clock`, `R: CommandRunner`)** inside hot paths, library modules, and single-service orchestrators where the concrete type is known at construction time.
- **Use trait objects (`Arc<dyn Capability>`)** when storing heterogeneous capabilities in an application container, crossing dyn-compatible service boundaries, or keeping public structs free of cascading generic parameters.
- For async methods:
  - Static dispatch: native `async fn` in traits (or RPITIT with explicit `+ Send` bounds when spawned on multithreaded Tokio).
  - Trait objects: `#[async_trait]` where the workspace already uses it.
- Keep traits narrow (typically 1–4 methods) and focused on one cohesive effect (`Clock`, `CommandRunner`, `ForgeClient`, `Notifier`).

## Canonical Pattern

```rust
use std::time::{Duration, SystemTime};

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum CommandOutcome {
    Exited { code: i32, stdout: String, stderr: String },
    /// Terminated by an OS signal (e.g., `ExitStatus::code() == None` on Unix).
    Signaled { signal: Option<i32>, stdout: String, stderr: String },
    TimedOut { after: Duration },
}

#[derive(Debug, thiserror::Error)]
pub enum CommandError {
    #[error("spawn failed: {0}")]
    Spawn(String),
}

pub trait CommandRunner: Send + Sync {
    fn run(&self, program: &str, args: &[String], timeout: Duration)
        -> Result<CommandOutcome, CommandError>;
}

pub trait Clock: Send + Sync {
    fn now(&self) -> SystemTime;
}

/// Production implementation (`Live R`): owns OS process-group, pipe bounds, and real timeouts.
pub struct LiveCommandRunner;
/// Production clock (`Live R`).
pub struct SystemClock;

/// Domain service parameterized over narrow capabilities.
pub struct Checker<R, C> {
    runner: R,
    clock: C,
}
```

## Building `Test R`

- Put shared fakes behind `#[cfg(test)]` inside the owning crate, or behind an explicit `test-utils` feature flag when downstream integration tests reuse them.
- Model stateful fakes with `Mutex<FakeState>` or `VecDeque<ScriptedOutcome>` so tests can inspect recorded inputs and inject exact sequences (`TimedOut`, `Retryable`, `Conflict`, `Success`).
- For Tokio timers and timeouts (requires Tokio's `test-util` feature), use `#[tokio::test(start_paused = true)]`: paused `tokio::time::sleep` calls auto-advance virtual time when no tasks are runnable, so tests avoid real waits without manual sleeps. When jumping to a specific instant with `tokio::time::advance(...)`, synchronize via an explicit observable signal (such as a `oneshot` sent after the state update or the task's `JoinHandle`) rather than relying on `yield_now()`.
- Pair capability results with **wrapped-struct enums** and **linear consuming typestates** (`rust-enum-typestate`): e.g., an uncertain side-effect outcome returns an `UncertainSubmission` state whose only follow-up calls `R::reconcile(...)` instead of retrying blindly.

## What Still Needs Real `Live R` Tests

- **SQLite / Postgres stores:** run queries, migrations, FTS5 integrity checks, and transactions against a real `TempDir` SQLite DB or disposable Postgres schema.
- **Process/filesystem containment:** run `LiveCommandRunner` and safe-open helpers against real tempdirs, real symlinks, real FIFOs, and real child process groups—always under bounded test timeouts.
- **HTTP clients/servers:** bind a local loopback server on `127.0.0.1:0` to verify real headers, status codes, body caps, and deserialization.
