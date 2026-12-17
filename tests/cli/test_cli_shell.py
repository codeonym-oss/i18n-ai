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

from i18n_ai.application.exports.locale import ListLocalesQuery, ListPresetsQuery, LocaleView
from i18n_ai.application.exports.provider import ListModelsQuery, ListProvidersQuery
from i18n_ai.cli import interactive
from i18n_ai.cli.app import app
from i18n_ai.cli.shell import Shell, ShellCompleter, split_words
from i18n_ai.cli.shell.loop import EXIT
from i18n_ai.cli.shell.values import Value, Values, paths
from i18n_ai.cli.shell.words import unquote

ROOT = get_command(app)
# Typer forces colors on CI (GITHUB_ACTIONS, FORCE_COLOR): the tests read the text alone.
ANSI = re.compile(r"\x1b\[[0-9;]*m")


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("COLUMNS", "200")


class FakeValues(Values):
    """The values a project with the openai key set would offer, without the network."""

    def __init__(self) -> None:
        super().__init__(send=lambda query: _nothing())
        self.asked: list[str] = []

    def locales(self) -> tuple[Value, ...]:
        return (Value("en", "English"), Value("fr", "French"), Value("de", "German"))

    def presets(self) -> tuple[Value, ...]:
        return (Value("i18next", "i18next"), Value("icu", "next-intl"))

    def providers(self) -> tuple[Value, ...]:
        return (Value("openai", "installed, key set"), Value("ollama", "not installed"))

    def models(self, provider: str) -> tuple[Value, ...]:
        self.asked.append(provider)
        return (Value("gpt-5", "recommended"), Value("gpt-4.1-mini"))


async def _nothing() -> None:
    return None


def complete(line: str, values: Values | None = None) -> list[str]:
    found = ShellCompleter(ROOT, values).get_completions(Document(line), CompleteEvent())
    return [c.text for c in found]


def offered(line: str) -> list[str]:
    return complete(line, FakeValues())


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


# Completion of i18n-ai's values


def test_completes_locale_codes_with_their_names() -> None:
    found = list(
        ShellCompleter(ROOT, FakeValues()).get_completions(
            Document("generate -t f"), CompleteEvent()
        )
    )
    assert [c.text for c in found] == ["fr"]
    assert found[0].display_meta_text == "French"
    assert offered("scan --source E") == ["en"]


def test_completes_the_locale_after_the_last_comma() -> None:
    assert offered("generate --target fr,d") == ["fr,de"]


def test_completes_presets_and_providers() -> None:
    assert offered("scan --preset i1") == ["i18next"]
    assert offered("providers install ol") == ["ollama"]
    assert offered("auth login op") == ["openai"]


def test_completes_a_model_provider_first_then_its_models() -> None:
    values = FakeValues()
    assert complete("generate -m op", values) == ["openai:"]
    assert values.asked == []  # no model list until a provider is named
    assert complete("generate -m openai:gpt-5", values) == ["openai:gpt-5"]
    assert complete("providers check openai:", values) == ["openai:gpt-5", "openai:gpt-4.1-mini"]
    assert values.asked == ["openai", "openai"]


def test_completes_paths_from_the_working_directory(tmp_path: Path) -> None:
    (tmp_path / "examples" / "i18next").mkdir(parents=True)
    (tmp_path / "examples" / "notes.txt").write_text("", encoding="utf-8")
    (tmp_path / "my locales").mkdir()
    (tmp_path / ".git").mkdir()

    assert offered("scan ex") == ["examples/"]
    assert offered("scan examples/") == ["examples/i18next/", "examples/notes.txt"]
    assert offered("generate -o 'my") == ["'my locales/'"]
    assert ".git/" not in offered("scan ")
    assert offered("scan .g") == [".git/"]
    assert paths("missing/") == ()


def test_values_are_fetched_once_and_a_failing_source_gives_nothing() -> None:
    sent: list[object] = []

    async def send(query: object) -> object:
        sent.append(query)
        if isinstance(query, ListModelsQuery):
            raise RuntimeError("unreachable")
        if isinstance(query, ListLocalesQuery):
            return (LocaleView("fr", "French", "ltr"),)
        return ()

    values = Values(send)  # type: ignore[arg-type]
    assert values.locales() == (Value("fr", "French"),)
    assert values.locales() == (Value("fr", "French"),)
    assert values.models("openai") == ()
    assert values.models("openai") == ()
    assert values.presets() == ()
    assert [type(query) for query in sent] == [ListLocalesQuery, ListModelsQuery, ListPresetsQuery]
    assert ListProvidersQuery not in [type(query) for query in sent]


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
