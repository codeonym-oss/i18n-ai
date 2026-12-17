# 002: The record is a JSON Lines file per project in the state directory, the last 200 runs

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** where do past runs live, and in what shape?

**Decision:** **`runs/<key>.jsonl` in i18n-ai's state directory, one line per run, keyed by the project's
directory** (a short hash of its resolved path, plus its name to stay readable: `web-3fa9c2.jsonl`). Appending is one
write; the file is cut to the last 200 runs when it passes 250.

- **The project** is the working directory the run started in, as `answers.json` keys its answers: the same place
  i18n-ai keeps what it remembers about a project.
- **Not beside the locales** like the fallback record (#15 decision 009): the fallbacks are part of the tree's state
  and travel with it; the history is one person's, and would churn every commit.
- A line that cannot be read is skipped; a file that cannot be written loses the run with a warning in the log, never
  the run's result. Losing the history costs nothing but the trends.

- **Why:** JSON Lines appends without reading the file back, survives a crash mid-run (one partial line, skipped),
  and is readable by hand.
- **Not chosen:** SQLite (a schema and migrations for a list of 200 rows); one JSON array (rewritten whole on every
  run).
