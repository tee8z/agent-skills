# Go Capability Boundaries (`Live R -> Test R`)

## Choosing the Interface Shape

- **Define small interfaces at the consumer** (1–3 methods), following Go's standard idiom ("accept interfaces, return structs").
- Always pass `context.Context` as the first argument of any I/O, sleep/wait, or cancellable capability method (if an interface exposes a raw timer channel like `After(d)`, callers must `select` on both the timer channel and `ctx.Done()`).
- Inject dependencies explicitly via a `Deps` struct or constructor (`NewService(deps)`) instead of mutating package-level `var now = time.Now` globals (which break `t.Parallel()` and hide coupling).

## Canonical Pattern

```go
package worker

import (
	"context"
	"time"
)

type Clock interface {
	Now() time.Time
	Sleep(ctx context.Context, d time.Duration) error
}

type CommandOutput struct {
	ExitCode int
	Stdout   string
	Stderr   string
	TimedOut bool
}

type CommandRunner interface {
	Run(ctx context.Context, program string, args []string) (CommandOutput, error)
}

type Service struct {
	clock  Clock
	runner CommandRunner
}

func NewService(clock Clock, runner CommandRunner) *Service {
	return &Service{clock: clock, runner: runner}
}
```

## Building `Test R`

- Keep concrete fakes in `*_test.go` (or an `internal/testutil` package when shared across packages), protected with `sync.Mutex` so tests safely run with `t.Parallel()` and `go test -race`.
- For timers and cancellation, use a controllable fake clock or Go's deterministic virtual-time primitives (`testing/synctest`, available by default in Go 1.25+ or behind `GOEXPERIMENT=synctest` in Go 1.24) instead of real `time.Sleep`.
- Return domain-typed sentinel or wrapped errors (`errors.Is` / `errors.As`) from both `Live` and `Fake` implementations so retry/backoff/abort logic exercises identical branches.
- Compile-time check interface satisfaction on both `Live` and `Fake` types:
  ```go
  var _ CommandRunner = (*LiveCommandRunner)(nil)
  var _ CommandRunner = (*FakeCommandRunner)(nil)
  ```

## What Still Needs Real `Live R` Tests

- **HTTP clients & servers:** use `httptest.NewServer` / `httptest.NewTLSServer` on loopback to verify request framing, headers, status handling, timeouts, and context cancellation.
- **SQL & migrations:** run real queries against an ephemeral SQLite or Postgres instance, never a mocked `sql.DB` row matcher when testing query semantics.
- **OS processes, signals, and filesystems:** test the `Live` adapter with `t.TempDir()`, real process groups (`SysProcAttr{Setpgid: true}`), and `go test -race` under tight context deadlines.
