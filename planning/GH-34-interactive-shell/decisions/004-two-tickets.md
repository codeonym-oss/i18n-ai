# 004: Two tickets: the shell first, then the values

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** how does the story split?

**Decision:** **two vertical tickets, in this order:**

1. **The shell runs every command** (decisions 001, 003): `i18n-ai shell`, the loop, the shell's own words,
   history, and completion of commands, options and choices from the tree.
2. **The shell completes i18n-ai's values** (decision 002): locale codes, paths, presets, providers and models.

- **Why:** the first is useful alone (every command, instantly, with history); the second is pure completion and
  touches nothing the first ships.
- **Not chosen:** one ticket (two separable reviews in one); three (a ticket per value source is too thin to check
  end to end).
