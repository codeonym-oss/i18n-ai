"""The TUI's theme, as the person last picked it, unless `I18N_AI_THEME` names one."""

import json
from pathlib import Path

import pytest

from i18n_ai.runtime.answers import state_directory
from i18n_ai.runtime.theme import load_theme, save_theme


def test_dark_until_one_is_picked() -> None:
    assert load_theme() == "dark"


def test_the_picked_theme_is_remembered() -> None:
    save_theme("light")

    assert load_theme() == "light"
    assert json.loads((state_directory() / "tui.json").read_text()) == {"theme": "light"}


def test_the_environment_wins_for_a_session(monkeypatch: pytest.MonkeyPatch) -> None:
    save_theme("light")
    monkeypatch.setenv("I18N_AI_THEME", "dark")

    assert load_theme() == "dark"


@pytest.mark.parametrize("content", ["{not json", '{"theme": "sepia"}', '["light"]'])
def test_what_cannot_be_read_is_dark(content: str) -> None:
    state_directory().mkdir(parents=True, exist_ok=True)
    (state_directory() / "tui.json").write_text(content)

    assert load_theme() == "dark"


def test_an_unknown_theme_in_the_environment_is_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    save_theme("light")
    monkeypatch.setenv("I18N_AI_THEME", "sepia")

    assert load_theme() == "light"


def test_a_state_directory_that_cannot_be_written_keeps_nothing(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    blocked = tmp_path / "file"
    blocked.write_text("")
    monkeypatch.setenv("I18N_AI_STATE_DIR", str(blocked / "state"))

    save_theme("light")  # no error

    assert load_theme() == "dark"
