# 003: History in the state directory; help, tui, clear and exit at the prompt

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** what does the shell keep, and which words does it understand besides the commands?

**Decision:**

- **History** goes to `shell_history` in i18n-ai's state directory (`runtime.answers.state_directory()`), with
  the grey suggestion from history (`AutoSuggestFromHistory`). No line carries a secret: `auth login` asks for
  the key hidden, so no filter is needed.
- **Words of the shell itself:** `help` (the commands, or `help generate` for one), `tui` (opens the TUI and
  comes back to the prompt), `clear`, `exit` / `quit` / Ctrl+D. Ctrl+C clears the line. A line may start
  with `i18n-ai`; `shell` inside the shell says it is already open.
- A bottom bar names the working directory and the keys: Tab, →, `help`, `exit`.
- `i18n-ai shell` off a terminal refuses with one line and exit code 2: it has nothing to read lines from.

- **Why:** the same words as acli-py's shell, so the two tools feel alike; the state directory already holds the
  interactive answers and is the documented place for what i18n-ai keeps.
- **Not chosen:** a `dry-run` toggle like acli-py's (i18n-ai's `--dry-run` belongs to `generate` only).
