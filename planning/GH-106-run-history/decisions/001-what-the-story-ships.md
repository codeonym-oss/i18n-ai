# 001: Recent runs, the History page, Home's trends and the run's pace; no swim lanes

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** which parts of what #67 left out (its decision 001) does this story ship?

**Decision:**

- **A record of past runs**, written by every generation and every retry, whichever mode started it.
- **Home:** the "Recent runs" panel and the KPI cards' trend (a delta and a sparkline over the last runs), as the v2
  design draws them.
- **A History page** in the sidebar: the runs, newest first; the one under the cursor in full.
- **The run screen:** elapsed time, time left and the throughput (messages a minute) as a sparkline, from the run's
  own events.
- **`i18n-ai history`:** the same list in the scripted mode, so the record is not a TUI-only thing.

- **Not in it: per-call swim lanes.** The engine reports jobs (a file into a target), not model calls; drawing calls
  would change the progress events and the engine for a view nobody has asked for since. Time left and throughput
  come from jobs and messages, which exist.
- **Why:** everything here reads one new thing, the record; each piece is useful alone.
- **Not chosen:** the record alone, with no screen (nothing to see); swim lanes too (an engine change).
