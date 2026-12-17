# 001: The progress line shows the time left and the rate, without a sparkline

**Date:** 2026-12-17 (building; self-answered, the person delegated every choice)

**Question:** `impl.md` puts a sparkline of the messages ended per 10 seconds after the rate, and the run's average
rate on the line once it ends. Built, how do they read?

**Decision:** **neither.** The line gains `~37s left · 36/min` while the run goes (the time left only, when narrow).

- **Why:** at 160 columns the sparkline wrapped the line onto a second row, and since messages end in a job's lump
  (a file at once), its bars were one spike on a flat line: noise, not a trend. Ended, the receipt replaces the
  progress card, so an average rate there would never be seen.
- **Not chosen:** the sparkline in the status bar (a second place to read the same pace).
