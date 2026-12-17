# Keep a history of runs, and show it in the TUI

## Goal

i18n-ai forgets a run once its receipt is closed. The v2 design (#67) drew what a memory of runs gives, and #67 left
it for later (its decision 001): recent runs and trends on Home, a History page, and the run's pace. This story keeps
a record of every run and ships its readers.

## What it delivers

- **A record of runs** per project, in i18n-ai's state directory, written by every generation and retry from the
  CLI, the shell or the TUI (decisions 002–004), and `i18n-ai history` to list it.
- **Home:** "Recent runs", and each KPI card's delta and sparkline over the last runs.
- **History:** a sidebar page with the runs, and the selected run's files and outcomes.
- **Run:** elapsed, time left and messages a minute while a run goes.

## Rules every ticket keeps

- **The history never fails a run:** reading or writing it may fail silently (logged), never the generation.
- **One record:** every reader goes through `ListRunsQuery`; nothing else reads the file.
- **#67's rules:** colours from the `aurora` theme, widgets from `cli/tui/kit/`, snapshots at 160×45 and 80×24,
  `textual` only in `cli.tui`.

## Tickets, in the order they ship

1. **Record every run, and list them** (decisions 002–004).
2. **Home shows recent runs and trends.**
3. **The History page.**
4. **The run screen shows its pace.**

## Not part of it

- Per-call swim lanes (decision 001): the engine reports jobs, not calls.

## Done when

- [ ] Two runs on an `examples/` tree with the fake model, one from the CLI and one from the TUI, both show in
      `i18n-ai history`, on Home's "Recent runs" and on the History page.
- [ ] Home's cards show a delta and a sparkline once there are two runs.
- [ ] A run shows its time left and throughput while it goes.
