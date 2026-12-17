"""The shell's read-run loop: each line runs the real command in this process, and whatever the
command does, the prompt comes back."""

import shlex
from collections.abc import Callable
from pathlib import Path

import typer
from prompt_toolkit import PromptSession
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.completion import ThreadedCompleter
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import FileHistory
from prompt_toolkit.input import Input
from prompt_toolkit.output import Output

from .completer import PROGRAM, Command, ShellCompleter

EXIT = "exit"
PROMPT = f"{PROGRAM}> "


class Shell:
    """Reads lines and runs them; `say` prints the shell's own lines."""

    def __init__(
        self,
        root: Command,
        *,
        history: Path,
        say: Callable[[str], None] = print,
        completer: ShellCompleter | None = None,
    ) -> None:
        self.root = root
        self.history = history
        self.say = say
        self.completer = completer or ShellCompleter(root)

    def toolbar(self) -> HTML:
        """The bar under the prompt: where commands run, and the keys."""
        return HTML(
            f" {Path.cwd()} │ Tab completes · → takes the grey suggestion · "
            "<b>help</b> · <b>tui</b> · <b>exit</b>"
        )

    def run(self, input: Input | None = None, output: Output | None = None) -> None:
        """Read and run lines until `exit` or Ctrl+D; Ctrl+C clears the line."""
        self.history.parent.mkdir(parents=True, exist_ok=True)
        session: PromptSession[str] = PromptSession(
            history=FileHistory(str(self.history)),
            completer=ThreadedCompleter(self.completer),
            auto_suggest=AutoSuggestFromHistory(),
            complete_while_typing=True,
            bottom_toolbar=self.toolbar,
            input=input,
            output=output,
        )
        self.say(f"Type a command without '{PROGRAM}'. Tab completes; 'help' lists the commands.")
        while True:
            try:
                line = session.prompt(PROMPT)
            except KeyboardInterrupt:
                continue
            except EOFError:
                return
            if self.execute(line) == EXIT:
                return

    def execute(self, line: str) -> int | str | None:
        """Run one line: `EXIT` to leave, else the command's exit code (None for no command)."""
        line = line.strip()
        if not line or line.startswith("#"):
            return None
        try:
            args = shlex.split(line)
        except ValueError as error:
            self.say(f"Can't read that line: {error}.")
            return 2
        if args[:1] == [PROGRAM]:
            args = args[1:]
        if not args:
            return None
        head = args[0]
        if head in (EXIT, "quit"):
            return EXIT
        if head == "clear":
            self.say("\033[2J\033[H")
            return None
        if head == "shell":
            self.say("The shell is open already.")
            return None
        if head == "help":
            args = [*args[1:], "--help"]
        return self.invoke(args)

    def invoke(self, args: list[str]) -> int:
        """Run an `i18n-ai` command line in this process; return its exit code."""
        try:
            result = self.root.main(args, prog_name=PROGRAM, standalone_mode=False)
        except SystemExit as leaving:
            return leaving.code if isinstance(leaving.code, int) else 1
        except typer.Abort:
            self.say("Aborted.")
            return 1
        except Exception as error:
            # Click's own errors (a usage error, a bad parameter) show as the CLI shows them
            show = getattr(error, "show", None)
            if not callable(show):
                raise
            show()
            return int(getattr(error, "exit_code", 1))
        return result if isinstance(result, int) else 0
