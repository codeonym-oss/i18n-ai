# TUI: the Providers page (impl)

## Read first

- `cli/tui/kit/shell.py`: `SECTIONS`, `Sidebar` (highlights by the section's index), `ShellScreen`.
- `cli/tui/app.py`: modes per section, `_commands` (the palette's sections, with `_SECTIONS`' hints and keys).
- `cli/tui/setup.py`: how the setup lists models (`ListModelsQuery`), installs (`InstallProviderCommand`) and gives
  a key (`SetProviderKeyCommand`), with notices for refusals. `cli/tui/confirm.py`: `ConfirmScreen`.
- `cli/tui/review.py`: a `DataTable` beside a detail pane.

## Design

- **Sidebar:** a "MANAGE" label (a disabled option) after Review, then Providers; the highlight is found by the
  section's id, not its index, so the label shifts nothing.
- `providers.py`: `ProvidersScreen(ShellScreen)`, `SECTION = "providers"`. A `DataTable` (Provider, Package,
  Installed, Key) from `ListProvidersQuery`; beside it a card for the highlighted one: its package, key variable and
  where the key comes from, and its models (`ListModelsQuery`, in a worker, with the listing's problem when not
  live). Keys: `i` install, `k` give a key (a password `Input` appears; `Enter` saves to the keyring, `Esc` cancels),
  `x` remove the key from the keyring (after `ConfirmScreen`). Each action reloads the table and keeps the cursor.
- `app.py`: the `providers` mode, `action_providers` (`ctrl+k`? no: no global key; the palette and the sidebar).

## Steps

1. Sidebar label and lookup by id. → check: existing sidebar tests and snapshots unchanged but for the new rows.
2. The screen's table and detail. → check: Pilot: open from the palette; openai's row says the key is missing.
3. Give a key, remove it (with the memory keyring), install (with the installed catalog: "already installed").
   → check: Pilot tests through each key.
4. Snapshots at 160×45 and 80×24. → check: read the new snapshots.
5. Docs: Getting started, a paragraph on the Providers page.

## Risks

- Every screen's snapshot changes (the sidebar gains two rows): regenerate on purpose, read each diff.
