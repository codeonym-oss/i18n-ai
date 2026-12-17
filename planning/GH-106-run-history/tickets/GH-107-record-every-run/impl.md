# Record every run, and list them with i18n-ai history (impl)

## Read first

- `application/intents/locale/commands/generate_locales/handler.py`: the run is the `try` around the engine; the
  `finally` writes the fallback record. `retry_fallbacks/handler.py`: same shape.
- `application/ports/locale/fallbacks.py` (`IFallbackRecord`) and `infra/adapters/filesystem/fallback_record.py`:
  the model for the new port and adapter.
- `di/platform/filesystem.py`: where the adapter is provided. `runtime/answers.py`: `state_directory()`.
- `cli/handlers/presets.py`: a read-only command (`run(flow)`); `cli/rendering/`: the tables.

## Design

- **Port** `application/ports/history.py`: `RunRecord` (kind, started, finished, tree, source, targets, model,
  results: tuple of `RunFile(file, target, status, translated, reused)`, fallbacks: int) with derived `duration`,
  `counts()`, `messages`; `IRunHistory` with `append(record)` and `read() -> tuple[RunRecord, ...]` (oldest first).
- **Handlers:** both take `IRunHistory`; they note `started = datetime.now(UTC)` just before the engine runs, and in
  the `finally` append a `RunRecord` built from the results so far (a run cut short records what it did). Nothing is
  appended when the handler raises before the engine (refusals).
- **Query** `ListRunsQuery` (in `intents/history/queries/list_runs/`): the runs, newest first.
- **Adapter** `infra/adapters/filesystem/run_history.py`: `JsonLinesRunHistory(directory, project)`; the file
  `runs/<project-name>-<sha256(project)[:8]>.jsonl`; append one JSON line (with `"version": 1`); when the file
  passes 250 lines, rewrite it with the last 200; an unreadable line is skipped; any `OSError` is logged at warning
  and swallowed.
- **DI:** `FileSystemProvider` provides it with `state_directory() / "runs"` and `Path.cwd()`.
- **CLI:** `i18n-ai history [--limit N]` (default 20): a table (when, kind, targets, model, written/partial/failed,
  messages, duration), or "No runs yet in <project>."

## Steps

1. `RunRecord` and its derived values. → check: unit tests on `duration`, `counts()`, `messages`.
2. The adapter: append, read, the cut to 200, a bad line skipped, an unwritable directory swallowed. → check:
   `tests/infra/test_run_history.py`.
3. `ListRunsQuery` and its handler. → check: through the mediator with a memory history.
4. Generate handler appends (done, partial, cut short by an engine error); dry-run and a refusal append nothing.
   → check: the existing generation tests' fixtures with a memory `IRunHistory`.
5. Retry handler appends a `retry` record. → check: retry test.
6. DI wiring, the `history` command and its rendering. → check: `tests/cli/test_cli.py` runs `generate` with the
   fake model, then `history`, and reads the row; `history` with no runs.
7. Docs: `i18n-ai history` in the commands reference; the state directory paragraph names `runs/`. → sphinx `-W`.

## Tests

The record's arithmetic; the adapter on a `tmp_path`; the handlers through the mediator with a memory history (in
`tests/support/fakes.py`); the command end to end with the fake model.

## Risks

- The handlers' tests build them by hand: each gains the new port (a memory fake).
- Windows: the file name has no `:`; the path is hashed, not copied.
