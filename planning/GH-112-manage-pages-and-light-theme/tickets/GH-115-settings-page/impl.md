# GH-115 Settings page: implementation

## Read first

- `src/i18n_ai/runtime/settings.py` (`build_settings`, `Settings`, `GENERATION`)
- `src/i18n_ai/runtime/config/generation.py` (the defaults)
- `src/i18n_ai/runtime/answers.py` (`state_directory`), `runtime/theme.py`
- `src/i18n_ai/cli/tui/app.py` (modes, `action_look`, palette), `cli/tui/kit/shell.py` (`SECTIONS`, `MANAGE`)
- `src/i18n_ai/cli/tui/providers.py`, `history.py` (Manage pages to match)
- Story decisions 002, 003; this ticket's 001, 002

## Steps

1. **Sources.** `Settings.sources: dict[str, Source]` with `Source = Literal["environment", ".env", "default"]`;
   `build_settings` records which `I18N_AI_*` names were set before reading `.env`.
   → check: `tests/test_settings.py`: set in the environment → `environment`; only in `.env` → `.env`; in both →
   `environment` with the environment's value; neither → `default`.
2. **One theme switch.** `I18nAiApp.use_theme(name)` switches and saves; `action_look` calls it with the other.
   → check: the existing palette and shell theme tests still pass.
3. **The page.** `cli/tui/settings.py` `SettingsScreen(settings)`:
   - *Run defaults* card: model, batch size, concurrency, attempts; each value, its source, and the variable that
     sets it; a note that they are set in the environment or `.env`. No model → "none · pick one with --model".
   - *Theme* card: an option list of dark and light, the current one marked; selecting one calls `use_theme`.
   - *Kept in* card: the state directory and what is in it (answers, runs, shell history, theme), each present
     or not, runs counted.
   → check: `tests/tui/test_settings_page.py`: model from the environment shows it with "environment"; unset shows
   "default"; picking light switches the app's theme and `load_theme()` returns light; the state card lists runs.
4. **Wire it.** `SECTIONS["settings"]`, `MANAGE += ("settings",)`, app mode and `action_settings`, the palette
   hint. → check: sidebar and palette tests list Settings.
5. **Snapshots** `test_settings[160x45|80x24]`, checked by eye. Docs: getting-started's Manage paragraph.

## Risks

- Snapshots must not show the real state directory path: tests set `I18N_AI_STATE_DIR`, the page shows it with
  `~` for the home directory only when under it; the snapshot test fixes a path.
- A theme switch from the palette while on Settings must update the mark: the page reads the app's theme on
  `on_screen_resume` and on the app's theme-changed signal.
