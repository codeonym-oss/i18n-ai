# 001: The shell is a prompt_toolkit loop that runs the Typer app in-process

**Date:** 2026-12-17 (grilling, self-answered; the person delegated every choice: "build them autonously, do griling yourself")

**Question:** what reads the lines, and how does a line run?

**Decision:** **a `prompt_toolkit` `PromptSession` reads each line; the line is split with `shlex` and run by
the real Click command behind `app` (`main(args, standalone_mode=False)`), in the same process**, as acli-py's
`acli-py shell` does.

- `prompt-toolkit` becomes a declared dependency. It is already installed through `questionary`, so nothing new
  reaches the user; declaring it keeps the import honest.
- A command's exit (`typer.Exit`, `SystemExit`) and Click's usage errors end that command, never the shell: the
  error is shown as the CLI shows it and the prompt comes back.
- The commands' own prompts (`generate`'s questions, `auth login`'s hidden key) work as they do at a terminal:
  the shell is synchronous, so a command owns the terminal while it runs.

- **Why:** in-process means instant commands and one source of truth: the shell can never offer a command or
  option the CLI does not have. acli-py proves the shape, and the person asked to follow it (#15 decision 006).
- **Not chosen:** `click-repl` (unmaintained, no value completion); a subprocess per line (a second or more of
  start-up per command, and no shared state); a Textual screen (that is the TUI's job, decision 006 of #15).
