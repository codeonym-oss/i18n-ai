# TUI: a light theme

Part of #112.

## Problem

The TUI is dark only; on a light terminal it is a black block, and some people read light text on dark poorly.

## The change

`aurora-light`, the Aurora roles on a light ground with its own heat scale (story decision 002). "Theme: light /
dark" in the palette switches it; `I18N_AI_THEME` sets it for a session; the choice is remembered in the state
directory (`tui.json`).

## Done when

- [ ] Every screen's snapshot in the light theme looks right (Home, setup, plan, run, review).
- [ ] The palette command switches it live; a restart keeps the choice; `I18N_AI_THEME` wins over it.
- [ ] Text on each surface keeps a 4.5:1 contrast (a unit test over the theme's pairs).
