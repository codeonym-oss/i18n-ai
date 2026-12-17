# Providers and Settings pages, and a light theme

## Goal

The v2 design (#67) draws a "Manage" group in the sidebar, with Providers and Settings, and #67 left them out (its
decision 001), as it left out a light theme (its decision 003). This story ships them.

## What it delivers

- **Providers:** every provider, installed or not, its key and where it comes from, its models; install it, give
  it a key, remove its key (decision 001).
- **A light theme,** `aurora-light`, picked from the palette, Settings or `I18N_AI_THEME`, and remembered
  (decision 002).
- **Settings:** the run defaults and where each comes from, the theme, and what i18n-ai keeps in its state
  directory (decision 003).

## Rules every ticket keeps

- **#67's rules:** colours from the theme's variables, widgets from `cli/tui/kit/`, snapshots at 160×45 and 80×24,
  `textual` only in `cli.tui`.
- **Nothing new underneath:** the pages send the existing queries and commands; the theme's choice is the only new
  thing kept.

## Tickets, in the order they ship

1. **The Providers page** (decision 001).
2. **A light theme** (decision 002).
3. **The Settings page** (decision 003).

## Not part of it

- Editing the run defaults from the TUI (decision 003); choosing a default model on the Providers page
  (decision 001).

## Done when

- [ ] The sidebar has a Manage group with Providers and Settings, reachable from the palette too.
- [ ] A provider can be installed and given a key from the Providers page, with the fake installer in tests.
- [ ] Every screen renders in the light theme (snapshots), and the choice survives a restart.
