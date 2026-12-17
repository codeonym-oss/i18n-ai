# 004: Three tickets: Providers, the light theme, Settings

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** how does the story split?

**Decision:** **1. The Providers page. 2. The light theme** (with its palette command and `I18N_AI_THEME`).
**3. The Settings page** (the defaults, the theme picker, the state directory). Settings goes last because it hosts
the theme's picker.

- Both pages go under a "Manage" group in the sidebar, as v2 draws it (with History, from #106).
- **Rules every ticket keeps:** #67's (one theme, the kit, snapshots at 160×45 and 80×24, `textual` only in
  `cli.tui`); nothing new underneath but the theme's remembered choice.
