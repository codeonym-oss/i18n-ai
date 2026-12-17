# Home: recent runs and the cards' trends (impl)

## Read first

- `cli/tui/home.py`: `_load` (a worker sending the scan and the fallbacks), `_figures`, `_coverage`.
- `cli/tui/kit/widgets.py`: `KpiTile`, `Card`. `cli/rendering/history.py`: `outcome`, `took` (from #107).
- `tests/tui/test_home.py` and `test_snapshots.py`: the Home tests and snapshots.

## Steps

1. `kit/spark.py`: `sparkline(values)` → `▁▂▃▄▅▆▇█` scaled to the largest; `ago(when, now)` → `2h`, `yday`, `Mon`,
   `Oct 28`. → check: unit tests.
2. `KpiTile` takes an optional `trend` (a sparkline) and `delta` (text and tone). → check: snapshot.
3. Home's `_load` also sends `ListRunsQuery`; `_figures` builds LAST RUN and the FALLBACKS delta from the runs;
   with none, LAST RUN shows "no run yet". → check: `test_home.py` with two recorded runs.
4. `_recent(runs)`: a `Card` "Recent runs" with five rows; with none, "Runs show here · ctrl+n". The coverage card
   and it sit in a `Horizontal` (2fr / 1fr); stacked when narrow. → check: Pilot test reads the rows; snapshots at
   160×45 and 80×24, with and without runs.
5. Docs: the Home paragraph in Getting started; the screenshot `docs/guide/tui.svg` regenerated. → sphinx `-W`.

## Tests

`sparkline` and `ago` as units; Home through `Pilot` with runs written by the real adapter (a generation with the
fake model, then Home); snapshots.

## Risks

- Snapshots of Home change (a fifth widget, LAST RUN): regenerate them on purpose and read the diff.
- Time-dependent text (`2h`): tests pass `now`, snapshots use runs at fixed times relative to a frozen clock.
