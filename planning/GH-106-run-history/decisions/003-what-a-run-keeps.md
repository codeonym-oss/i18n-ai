# 003: A run keeps its setup, its outcome per file and its timing

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** what does one entry hold?

**Decision:** an entry (`RunRecord`) holds:

- **when:** started and finished (UTC), so its duration;
- **what:** its kind (`generate` or `retry`), the tree's path and source locale, the targets, the model;
- **how it went:** each file result as the receipt has it (file, target, status, translated, reused), and the
  fallbacks left (messages written in their source text).

From these the readers derive the rest: the run's glyph and title, messages a minute, the trends. Nothing about the
messages' text is kept.

- **Why:** the receipt already has every count; keeping it per file lets the History page show the run's table
  without a second store.
- **Not chosen:** totals only (the History page would show nothing a recent-runs row does not); the messages
  themselves (a copy of the locales, and their text in a second place).
