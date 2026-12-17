# 004: The generation and retry handlers record the run, through a port

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** who writes the entry, so that the CLI, the shell and the TUI all record?

**Decision:** **a port, `IRunHistory` (`append`, `read`), in `application/ports`; the
`GenerateLocalesCommand` and `RetryFallbacksCommand` handlers append when their run ends**, done or failed part
way, never on a refusal before the run starts (nothing ran). A query, `ListRunsQuery(project)`, reads them back.
The adapter is in `infra/adapters/filesystem`; the container gives it the state directory.

- A failure to append is logged and swallowed by the adapter: the history never fails a run (decision 002).
- `--dry-run` and the TUI's plan record nothing: no run.

- **Why:** one place, below every interface; the same shape as `IFallbackRecord`.
- **Not chosen:** recording in the CLI and the TUI (two places to forget; the shell would need a third).
