# Python Capability Boundaries (`Live R -> Test R`)

## Choosing the Protocol Shape

- **Prefer `typing.Protocol`** (structural subtyping) over abstract base classes (`ABC`) or monkeypatching globals with `unittest.mock.patch`.
- Define frozen `@dataclass(frozen=True, slots=True)` value and error types at the capability boundary so `pyright` / `mypy` verify both `Live` and `Test` implementations statically.
- Inject capabilities explicitly into constructors or top-level orchestration functions rather than importing module-level singletons (`requests.get`, `datetime.now`, `subprocess.run`) directly inside business logic.

## Canonical Pattern

```python
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Protocol, Sequence


@dataclass(frozen=True, slots=True)
class CommandResult:
    exit_code: int | None
    stdout: str
    stderr: str
    timed_out: bool = False


class Clock(Protocol):
    def now(self) -> datetime: ...


class CommandRunner(Protocol):
    def run(self, argv: Sequence[str], *, timeout_s: float) -> CommandResult: ...


class LiveClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


class FakeClock:
    def __init__(self, current: datetime) -> None:
        self._current = current

    def now(self) -> datetime:
        return self._current

    def advance(self, delta: timedelta) -> None:
        self._current = self._current + delta
```

## Building `Test R`

- Provide deterministic `Test R` fakes via `pytest` fixtures (in-memory stores, `FakeClock`, `FakeCommandRunner`, `FakeHttpTransport`).
- Enforce invariants inside fakes (e.g., reject duplicate idempotency keys, enforce size limits, preserve ordering) so tests fail when business logic violates boundary contracts.
- Never use `time.sleep` in unit tests; inject a `Sleeper` / `Clock` protocol that records requested backoff durations and advances virtual time immediately.
- Run `pyright` (or `mypy`) on both `src/` and `tests/`, and bind fakes through protocol-typed variables or fixtures (for example, `clock: Clock = FakeClock(start)`) so structural mismatches fail type checking immediately when a `Protocol` changes.

## What Still Needs Real `Live R` Tests

- **Database/ORM layers (SQLAlchemy, asyncpg, sqlite3):** run real migrations, queries, and transactions against a temporary SQLite database or ephemeral Postgres instance.
- **HTTP/ASGI apps:** exercise FastAPI and Starlette apps via `httpx.AsyncClient(transport=ASGITransport(app=app))` (or a loopback port-0 server), and `aiohttp` apps via `aiohttp_client` / `TestServer`, to validate schemas, status codes, dependency injection, and auth middleware.
- **Subprocess/filesystem adapters:** run focused tests of the `Live` adapter against real `tmp_path` fixtures and bounded short timeouts.
