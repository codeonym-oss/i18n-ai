# 001: Trends only on what a run records: a LAST RUN card in place of LOCALES

**Date:** 2026-12-17 (ticket pass, self-answered; the person delegated every choice: "do griling yourself")

**Question:** the story asks for a delta and a sparkline on each KPI card. The code shows that the cards read the
tree's scan (coverage, messages, fallbacks now), while a `RunRecord` keeps what a run did (files, messages
translated, fallbacks it left, time). Can every card have an honest trend?

**Decision:** **no, so the cards keep the tree's figures as today, and the trend goes where the record is the
source:**

- **LAST RUN** takes the place of LOCALES (as in the v2 design): how long the last run took, how long ago, its
  jobs and failures, and a sparkline of the messages translated by each of the last runs. The locales stay visible
  as the heatmap's rows and in the status line.
- **FALLBACKS** gains the delta since the last run ended: the fallbacks now against those the last run left
  (`▼ 3` when the review cleared some).
- **COVERAGE** and **MESSAGES** have no trend: no run records the tree's coverage, and adding it would mean a scan
  after every run for a sparkline.
- **"Recent runs"** beside the heatmap: the last five, each with a glyph (● written, ◐ with fallbacks or partial,
  ✕ failed), a title (`ar de · 6 jobs`, `fr · retry 3 fallbacks`), the model and outcome, and how long ago.

This changes story decision 001's "the KPI cards' trend" to the two cards above.

- **Why:** a delta that compares a run's counts with the tree's state would mislead; the record is the truth for
  runs only.
- **Not chosen:** recording the coverage in each run (a scan after each run, and a second definition of coverage).
