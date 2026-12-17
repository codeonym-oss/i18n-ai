# 005: Four tickets: the record first, then each reader

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** how does the story split, and in what order?

**Decision:**

1. **Record every run, and list them:** the port, the adapter, the handlers appending, `ListRunsQuery`, and
   `i18n-ai history`. Useful alone, and checkable from the command line.
2. **Home shows recent runs and trends:** the "Recent runs" panel and the KPI cards' deltas and sparklines.
3. **The History page:** a sidebar section, the list and the selected run's results.
4. **The run screen shows its pace:** elapsed, time left, messages a minute as a sparkline. It reads only the
   run's events, so it needs no record and could ship first; it goes last as the least tied to the rest.

- **Why:** each ticket ships alone and the app works after each; the record comes first because 2 and 3 read it.
- **Rules every ticket keeps:** the #67 rules (one theme, the kit, snapshots at 160×45 and 80×24, `textual` in
  `cli.tui` only).
