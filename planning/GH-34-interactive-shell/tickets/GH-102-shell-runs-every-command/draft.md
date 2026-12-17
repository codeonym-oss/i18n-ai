# Shell: run every command at a prompt, with history

Part of #34.

## Problem

Every command starts a new process and is typed in full. Running several in a row (`scan`, `generate --dry-run`,
`generate`) means retyping the path and options, with no completion.

## The change

`i18n-ai shell` opens a prompt that runs any i18n-ai command in-process (decision 001), completes commands, options
and choices from the command tree, keeps history in the state directory, and understands `help`, `tui`, `clear`
and `exit` (decision 003). A command that fails or exits returns to the prompt.

## Out of scope

Completing values (locales, paths, presets, models): the next ticket.

## Done when

- [ ] `shell` appears in `i18n-ai --help`; off a terminal it refuses with one line.
- [ ] A line runs its command in-process; a usage error or `typer.Exit` brings the prompt back.
- [ ] Tab completes `gen` → `generate`, `generate --ta` → `--target`, `providers ` → its sub-commands,
      `--format ` → its choices.
- [ ] History is written to `shell_history` in the state directory.
