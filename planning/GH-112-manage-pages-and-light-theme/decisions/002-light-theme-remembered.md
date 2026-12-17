# 002: A light Aurora, picked from the palette or Settings, remembered for the person

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** how does the light theme look, how is it picked, and where is the choice kept?

**Decision:**

- **`aurora-light`:** the same roles as `aurora` (#67 decision 003: one theme, its variables) on a light ground:
  paper background, ink text, the violet, mint, amber and coral darkened to keep their contrast (4.5:1 for text),
  and its own heat scale. Every screen already takes its colours from the theme's variables, so no screen changes.
- **Picked** with "Theme: light / dark" in the palette and on the Settings page; `I18N_AI_THEME` (`dark`,
  `light`) sets it for a session.
- **Remembered** in i18n-ai's state directory, `tui.json`, beside `answers.json`; unreadable means dark.

- **Why:** #67 decision 003 made one theme the only source of colour precisely so a second could be added.
- **Not chosen:** following the terminal's background (no reliable way to read it across terminals); Textual's
  stock themes (they break the Aurora look and the heat scale).
