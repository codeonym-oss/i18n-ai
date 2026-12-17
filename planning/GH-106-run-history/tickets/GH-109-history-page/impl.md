# The History page (impl)

## Read first

- `cli/tui/kit/shell.py`: `SECTIONS` (glyph, label, action, tone), `Sidebar`, `ShellScreen`.
- `cli/tui/app.py`: the section actions (`action_home`, `action_review`), how screens are installed and switched.
- `cli/tui/kit/palette.py`: the commands the palette lists. `cli/tui/review.py`: a list beside a detail pane.
- `cli/rendering/history.py`: `outcome`, `took`; `kit/spark.py`: `ago` (from #108).

## Design

- `history.py`: `HistoryScreen(ShellScreen)`, `SECTION = "history"`: a `DataTable` of the runs (when, kind,
  targets, model, outcome, messages, took), newest first; beside it a card with the selected run: its tree, source,
  model, times, and a table of its files × targets with status and counts. Empty: "No runs yet · ctrl+n".
- The sidebar gains a "Manage" label and `history` (`↺`); `app.action_history`; the palette lists it; Home's
  "Recent runs" card title becomes clickable ("History →").
- Loads with `ListRunsQuery` on mount and on resume.

## Steps

1. The section in `SECTIONS` under a Manage group, the action, the palette entry. → check: Pilot: `ctrl+p`,
   "History", the page shows.
2. The table and the detail card. → check: Pilot with two recorded runs: rows, then the second's files on select.
3. Home's link. → check: Pilot click.
4. Snapshots at 160×45 and 80×24 with runs, and empty. → check: snapshot diff read.
5. Docs: a paragraph in Getting started.

## Risks

- `SECTIONS` order drives the sidebar's highlight index: the Manage label must not shift it (keep it out of
  `SECTIONS`, as a disabled option).
