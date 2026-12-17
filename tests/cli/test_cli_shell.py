"""`i18n-ai shell`: the words of a line, the completion from the real command tree, and the loop
running real commands in this process."""

import re
from pathlib import Path

import pytest
from prompt_toolkit.completion import CompleteEvent
from prompt_toolkit.document import Document
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput
from typer.main import get_command
from typer.testing import CliRunner

from i18n_ai.cli import interactive
from i18n_ai.cli.app import app
from i18n_ai.cli.shell import Shell, ShellCompleter, split_words
from i18n_ai.cli.shell.loop import EXIT
from i18n_ai.cli.shell.words import unquote

ROOT = get_command(app)
# Typer forces colors on CI (GITHUB_ACTIONS, FORCE_COLOR): the tests read the text alone.
ANSI = re.compile(r"\x1b\[[0-9;]*m")


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("COLUMNS", "200")


def complete(line: str) -> list[str]:
    found = ShellCompleter(ROOT).get_completions(Document(line), CompleteEvent())
    return [c.text for c in found]


def make_shell(said: list[str], history: Path) -> Shell:
    return Shell(ROOT, history=history, say=said.append)


# The words of a line


def test_words_split_like_a_shell() -> None:
    words = split_words("generate 'my locales/en' -t fr")
    assert words.done == ("generate", "my locales/en", "-t")
    assert words.current == "fr"


def test_words_after_a_space_start_an_empty_word() -> None:
    assert split_words("generate -t ").current == ""
    assert split_words("").done == ()


def test_words_accept_an_open_quote() -> None:
    words = split_words("scan 'my loc")
    assert words.done == ("scan",)
    assert words.current == "'my loc"
    assert unquote(words.current) == "my loc"


# Completion from the command tree


def test_completes_the_commands_and_the_shell_words() -> None:
    assert complete("gen") == ["generate"]
    assert complete("ex") == ["exit"]
    assert {"scan", "generate", "providers", "auth", "tui", "help"} <= set(complete(""))
    assert "shell" in complete("")  # the command exists; running it says the shell is open


def test_completes_a_group_s_sub_commands() -> None:
    assert complete("providers ") == ["check", "install", "list", "models"]
    assert complete("i18n-ai auth lo") == ["login", "logout"]


def test_completes_options_by_their_long_name() -> None:
    assert complete("generate --ta") == ["--target"]
    assert complete("generate --no-c") == ["--no-classify"]
    offered = complete("generate --")
    assert "--target" in offered
    assert "-t" not in offered
    assert "--help" not in offered


def test_completes_an_option_s_choices() -> None:
    assert "json" in complete("generate --format ")
    assert complete("scan -f ya") == ["yaml"]


def test_offers_the_options_once_the_arguments_are_given() -> None:
    assert "--target" in complete("scan locales ")
    assert complete("presets ") == []  # no argument and no option of its own


# The loop


def test_runs_a_command_in_this_process(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    said: list[str] = []
    assert make_shell(said, tmp_path / "h").execute("presets") == 0
    assert "i18next" in ANSI.sub("", capsys.readouterr().out)


def test_a_usage_error_comes_back_to_the_prompt(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shell = make_shell([], tmp_path / "h")
    assert shell.execute("generate --bogus") == 2
    assert shell.execute("nope") == 2
    assert "No such" in ANSI.sub("", capsys.readouterr().err)


def test_a_refusal_ends_the_command_not_the_shell(tmp_path: Path) -> None:
    shell = make_shell([], tmp_path / "h")
    assert shell.execute("scan missing -t fr") == 2
    assert shell.execute("presets") == 0


def test_the_shell_s_own_words(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    said: list[str] = []
    shell = make_shell(said, tmp_path / "h")
    assert shell.execute("exit") == EXIT
    assert shell.execute("quit") == EXIT
    assert shell.execute("  ") is None
    assert shell.execute("# a note") is None
    assert shell.execute("shell") is None
    assert shell.execute("scan 'open") == 2
    assert said == ["The shell is open already.", "Can't read that line: No closing quotation."]
    assert shell.execute("i18n-ai help scan") == 0
    assert "Usage: i18n-ai scan" in ANSI.sub("", capsys.readouterr().out)


def test_reads_lines_until_exit_and_keeps_them(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    history = tmp_path / "state" / "shell_history"
    said: list[str] = []
    with create_pipe_input() as pipe:
        pipe.send_text("presets\nexit\n")
        make_shell(said, history).run(input=pipe, output=DummyOutput())
    assert "i18next" in ANSI.sub("", capsys.readouterr().out)
    assert "+presets" in history.read_text().splitlines()


def test_ctrl_d_leaves(tmp_path: Path) -> None:
    with create_pipe_input() as pipe:
        pipe.send_text("\x04")
        make_shell([], tmp_path / "h").run(input=pipe, output=DummyOutput())


# The command


def test_the_shell_needs_a_terminal() -> None:
    result = CliRunner().invoke(app, ["shell"])
    assert result.exit_code == 2
    assert "the shell needs a terminal" in ANSI.sub("", result.output)


def test_the_shell_opens_at_a_terminal(monkeypatch: pytest.MonkeyPatch, state: Path) -> None:
    monkeypatch.setattr(interactive, "is_interactive", lambda no_input: True)
    ran: list[Shell] = []
    monkeypatch.setattr(Shell, "run", lambda self: ran.append(self))
    result = CliRunner().invoke(app, ["shell"])
    assert result.exit_code == 0
    assert ran[0].history == state / "shell_history"


def test_the_shell_is_listed_in_the_help() -> None:
    assert "shell" in ANSI.sub("", CliRunner().invoke(app, ["--help"]).output)
