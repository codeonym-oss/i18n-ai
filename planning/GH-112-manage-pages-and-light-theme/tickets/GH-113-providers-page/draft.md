# TUI: the Providers page

Part of #112.

## Problem

The TUI installs a provider and takes its key only inside the setup wizard, for the provider of one run. To see
which providers are ready, or to remove a key, you leave for `i18n-ai providers` and `i18n-ai auth`.

## The change

A Providers section in the sidebar's Manage group (and the palette): a table of every provider (installed, key and
where it comes from), and beside it the selected provider's models with actions to install it, give it a key
(hidden field, saved to the keyring) and remove its key (after a confirmation). Story decision 001.

## Done when

- [ ] The page lists the providers; the selected one's models show beside it.
- [ ] Install, give a key and remove a key work through the existing commands (fakes in tests).
- [ ] Snapshots at 160×45 and 80×24.
