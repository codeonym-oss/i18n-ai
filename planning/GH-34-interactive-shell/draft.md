# An interactive shell: every command at a prompt, with completion

## Goal

i18n-ai offers two interactive modes: the full-screen TUI, the default (#15), and `i18n-ai shell`, chosen
explicitly. The shell runs every command (`scan`, `generate`, `presets`, `providers`, `auth`, `tui`) at a prompt,
in process, as acli-py's `acli-py shell` does: completion of commands and options from the real command tree, and of
i18n-ai's own values (locale codes, tree paths, `provider:model` specs, preset names), with history.

Settled in #15's global pass (decision 006 there): a story of its own, sharing nothing with the TUI's screens.

## What it delivers

- `i18n-ai shell`: a prompt that runs any command without its `i18n-ai` prefix, instantly, and comes back after it,
  whatever the command did (decision 001).
- Tab completion of commands, options and choices, with their help beside them, and of the values: locales, paths,
  presets, providers and models (decision 002).
- History across sessions with grey suggestions; `help`, `tui`, `clear`, `exit` (decision 003).

## Rules every ticket keeps

- **One command tree:** the shell reads the Click tree behind `app`; it never lists a command or an option itself.
- **Nothing new underneath:** values come from existing queries (`ListPresetsQuery`, `ListProvidersQuery`,
  `ListModelsQuery`, `ListLocalesQuery`) and the file system; no ticket adds a query or a command handler.
- **Completion never fails loudly:** a source that errors yields nothing.
- **Layers:** `prompt_toolkit` stays inside `i18n_ai.cli.shell`.

## Tickets, in the order they ship

1. **The shell runs every command** (#102; decisions 001, 003, 004).
2. **The shell completes i18n-ai's values** (#103; decision 002).

## Not part of it

- A `dry-run` toggle (decision 003).
- Aliases or scripts of shell lines.

## Done when

- [ ] `i18n-ai shell` at a terminal runs `scan examples/i18next/locales`, then `generate … --dry-run`, then `exit`,
      in one process.
- [ ] Tab after `generate -t ` offers locale codes; after `--model openai:` the provider's models when its key is
      set.
- [ ] The commands' tests still pass, and the shell's completer and loop have their own.
