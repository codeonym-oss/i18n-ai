# Record every run, and list them with i18n-ai history

Part of #106.

## Problem

Nothing remembers a run once its receipt is gone: the TUI cannot show recent runs or trends, and there is no way to
see what ran yesterday.

## The change

A port `IRunHistory` (`append`, `read`) with a JSON Lines adapter in the state directory (story decisions 002, 003).
The generate and retry handlers append a `RunRecord` when their run ends (decision 004). `ListRunsQuery` reads them,
newest first. `i18n-ai history` prints them: when, kind, targets, model, files written / partial / failed,
messages, duration.

## Done when

- [ ] A `generate` with the fake model appends one entry; a `--dry-run` or a refusal appends none.
- [ ] A retry from the review appends a `retry` entry.
- [ ] An unwritable state directory leaves the run's result and exit code unchanged.
- [ ] `i18n-ai history` lists the runs newest first; with none, says so.
