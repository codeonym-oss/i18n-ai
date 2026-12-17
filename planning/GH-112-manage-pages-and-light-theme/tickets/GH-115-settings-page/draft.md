# TUI: the Settings page

Part of #112.

## Problem

The run defaults (`I18N_AI_MODEL`, batch size, concurrency, attempts) are invisible until a run uses them, and
nothing says where i18n-ai keeps what it remembers.

## The change

A Settings section in the Manage group: the generation defaults with each one's source (environment, `.env`, or
i18n-ai's default) and how to change it; the theme picker (dark, light); the state directory and what is in it.
Story decision 003.

## Done when

- [ ] With `I18N_AI_MODEL` set, the page shows it and its source; unset, the default.
- [ ] Picking light there switches the theme and remembers it.
- [ ] Snapshots at 160×45 and 80×24.
