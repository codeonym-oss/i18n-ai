# 001: Settings know where each run default came from

**Date:** 2026-12-17 (ticket pass, self-answered; the person delegated every choice)

**Question:** how does the page know whether `I18N_AI_MODEL` came from the environment, the project's `.env`, or
nowhere? `build_settings` loads `.env` into the environment, so once it has run the two look the same.

**Decision:** `build_settings` notes which `I18N_AI_*` defaults the environment already set before it reads `.env`,
and `Settings` keeps a `sources` mapping: each generation default's name to `environment`, `.env` or `default`.
The page reads `settings.sources`; nothing reads the environment twice.

- **Why:** the moment `.env` is loaded is the only moment the difference is known; recording it there keeps one
  reader of the environment (`runtime/settings.py`) and lets the page stay a view.
- **Not chosen:** re-parsing `.env` from the page (a second reader that can disagree with the first, and the TUI
  would read files outside the runtime layer); showing values without a source (the ticket asks for it).
