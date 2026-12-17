# 001: The values as the queries give them: CLDR's order, and the recommended models offline

**Date:** 2026-12-17 (ticket pass, self-answered; the person delegated every choice: "do griling yourself")

**Question:** the code shows two things story decision 002 did not know: `ListLocalesQuery` already orders CLDR's
locales by how often websites ship them, and `ListModelsQuery` returns the provider's recommended models when its
API cannot be reached. Does the completer add to either?

**Decision:** **no: it offers what the queries return, in their order.** This changes story decision 002 in two
places:

- **Locales:** `ListLocalesQuery`'s order (`en`, `fr`, `de`, … first), not "the tree's locales first". Finding the
  tree would mean scanning it from a half-typed line on every Tab; a target is usually a locale the tree lacks.
- **Models:** after `provider:`, the query's models, live or recommended. Without a key you still get the
  recommended ones, which is what `generate`'s prompt offers too.

- **Why:** one source of truth with the prompts and the TUI; no new logic in the completer.
- **Not chosen:** scanning the tree for `--source` / `--target` (slow on each Tab, a guess when the path is not
  typed yet).
