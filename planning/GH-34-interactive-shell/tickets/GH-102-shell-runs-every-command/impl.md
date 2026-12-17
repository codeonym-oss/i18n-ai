# Shell: run every command at a prompt, with history (impl)

## Read first

- `src/i18n_ai/cli/app.py`: the Typer `app` and its root callback (`invoke_without_command`).
- `src/i18n_ai/cli/handlers/tui.py`: `tui()`, called by the shell's `tui` word.
- `src/i18n_ai/cli/common/runner.py`: `run()` ends every command with `typer.Exit(code)`.
- `src/i18n_ai/cli/interactive/wizard.py`: `is_interactive()`.
- `src/i18n_ai/runtime/answers.py`: `state_directory()`.
- acli-py's `presentation/shell.py`: the shape followed (decision 001).

## Design

- `cli/shell/` (new package): `completer.py` (`ShellCompleter`: walks the Click tree for commands, options,
  choices), `loop.py` (`Shell`: `run()` reads lines with a `PromptSession`; `execute(line)` handles the shell's own
  words and hands the rest to `invoke(args)`, which calls `root.main(args, standalone_mode=False)` and turns
  `SystemExit`, Click errors and `Abort` into an exit code). `words.py`: `split_words(text)`, a tokenizer that
  tolerates an open quote, shared by both.
- `cli/handlers/shell.py`: the `shell` command. Off a terminal: one error line, exit 2. Else builds the Click
  command from `app` (imported inside the function: `app` imports the handler) and runs `Shell`.
- An import-linter contract `shell-alone`: `prompt_toolkit` only in `i18n_ai.cli.shell`.

## Steps

1. `split_words`: words of a partial line, the last one possibly open. → check: `test_shell.py::test_words_*`.
2. `ShellCompleter` for commands, sub-commands, options (long name, or short when typed) and choices; the shell's
   own words at the root. → check: completions for `gen`, `generate --ta`, `providers `, `generate --format `,
   `ex` (→ `exit`).
3. `Shell.execute` / `invoke`: `exit`/`quit`, `clear`, `help [cmd]`, `shell`, `tui`, a leading `i18n-ai`, a bad
   quote, a usage error (exit 2, prompt back), a command's `typer.Exit`. → check: tests on `execute` with the real
   `app`, reading the console output.
4. `Shell.run`: a `PromptSession` with `FileHistory(state_directory() / "shell_history")`,
   `AutoSuggestFromHistory`, `ThreadedCompleter`, a bottom toolbar; Ctrl+C clears, Ctrl+D leaves. → check: a test
   driving `run()` through `create_pipe_input()` and `DummyOutput`, then reading the history file.
5. The `shell` command and its registration in `app.py`; the off-terminal refusal. → check: `CliRunner` test for
   the refusal and for `shell` in `--help`.
6. `prompt-toolkit>=3.0.50` in `pyproject.toml` dependencies; the `shell-alone` contract. → check: `uv lock`,
   `lint-imports`.
7. Docs: a "Shell" page in `docs/guide/` beside the TUI's, and the README's command list. → check: `uv run
   sphinx-build -W docs docs/_build` (as CI does).

## Tests

At the seams: `split_words`, `ShellCompleter.get_completions` (a `Document`), `Shell.execute` with the real app,
`Shell.run` with a pipe input, and the `shell` command through `CliRunner`.

## Risks

- A command's own prompts (questionary) inside the shell: questionary starts its own prompt_toolkit application
  after the shell's prompt has returned, so they never overlap. Checked by hand with `generate` missing a target.
- `asyncio.run` per command: each command builds and closes its own loop, as from the command line.
