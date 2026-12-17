# Run: elapsed, time left and throughput (impl)

## Read first

- `cli/tui/run.py`: `RunScreen._progress` (the progress line: jobs, messages, retries, partial, failed, `_time()`),
  the injected `clock`, `_outcome` (messages ended by kind), `_total` (messages planned).
- `kit/spark.py` (from #108): `sparkline`.

## Design

- Elapsed is there already (`_time()`).
- **Pace:** `pace.py` (pure, no Textual): `Pace` records `(t, messages ended)` at each job's end; `rate()` is the
  messages a minute over the last 60 s of samples (all of them before a minute has gone); `left(total)` is the time
  left at that rate, `None` before the first job ends or when the rate is 0; `history()` the per-10-second buckets
  of messages ended, for the sparkline.
- The progress line gains `~2m10s left` and `48/min ▂▄▆▅` (hidden when narrow, but for the time left); finished,
  the line keeps the run's average rate.
- A timer refreshes the line every second while the run goes, so the clock and the estimate move between jobs.

## Steps

1. `Pace` with an injected clock. → check: units (no estimate before a job, steady rate, a stall, the window).
2. Feed it from `_finished`; show it in `_progress`; a 1 s `set_interval` while running. → check: Pilot test with a
   fake clock reading the line.
3. Snapshots at 160×45 and 80×24 mid-run (the existing run snapshot with a fixed clock). → check: snapshot diff read.

## Risks

- Snapshots with time: the clock is injected and the run snapshot already fixes it.
