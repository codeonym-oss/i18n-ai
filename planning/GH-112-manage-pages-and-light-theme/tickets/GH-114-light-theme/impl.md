# TUI: a light theme (impl)

## Read first

- `cli/tui/aurora.py`: `AURORA`, `HEAT` (the heat scale as variables); `aurora.tcss` reads only variables.
- `cli/tui/home.py`: the heatmap legend, the one place that writes the heat colours as literals.
- `cli/tui/app.py`: `__init__` registers the theme; `_commands` builds the palette.
- `runtime/answers.py`: `state_directory()`, and how `answers.json` is read and written (unreadable means default).

## Design

- `aurora.py`: `AURORA_LIGHT` (`aurora-light`, `dark=False`) with the same roles and variables, and its own heat
  scale; `THEMES = {"dark": AURORA, "light": AURORA_LIGHT}`.
- `runtime/theme.py`: `load_theme()` is `I18N_AI_THEME` when it names a theme, else `tui.json`'s `theme`, else
  `dark`; `save_theme(name)` writes `tui.json` in the state directory (an `OSError` is ignored, as the answers'
  are).
- The app registers both, starts on `load_theme()`; the palette offers "Theme: light" (or "Theme: dark"), which
  switches live and saves.
- Home's legend reads `$heat-N`, not the dark literals.

## Steps

1. Contrast test over both themes' text pairs (4.5:1), then `AURORA_LIGHT`. → check: the test.
2. `runtime/theme.py` with its tests (env wins, file, unreadable, unknown name). → check: tests.
3. The app and the palette command; the legend. → check: Pilot: switch, `app.theme`, `tui.json` written.
4. Light snapshots of Home, setup, plan, run and review at 160×45. → check: read each one.
5. Docs: `I18N_AI_THEME` in the reference, a line in Getting started.

## Risks

- Textual's own widgets (DataTable, Input, Select) take colours from the theme's base roles; read the light
  snapshots for unreadable ones.
