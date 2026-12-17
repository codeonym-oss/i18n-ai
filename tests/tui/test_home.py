"""Home: the tree at a glance, from its scan and its fallback record. The figures are counted by
hand from examples/i18next: the source (en) has 15 messages in common.json and 9 in
auth/login.json; French adds a plural form to each file; fr/common.json keeps 3 of its 16
(title, home, settings: its welcome breaks a placeholder), and fr/auth/login.json is missing."""

import dataclasses
from datetime import timedelta
from pathlib import Path

import pytest
from textual.widgets import Static

from i18n_ai.application.exports.locale import ResultStatus, RunKind
from i18n_ai.cli.tui.home import HomeScreen
from support.fakes import FakeGateway
from support.tui import a_run, fallen, ran, settle, tui


def figures(screen: HomeScreen) -> dict[str, tuple[str, str]]:
    """Each card's label: its figure and its note."""
    shown: dict[str, tuple[str, str]] = {}
    for tile in screen.query(".kpi"):
        label, value, note = (
            str(tile.query_one(part, Static).content)
            for part in (".kpi-label", ".kpi-value", ".kpi-note")
        )
        shown[label] = (value, note)
    return shown


def recent(screen: HomeScreen) -> list[str]:
    """The recent runs card, a line per row."""
    card = screen.query_one("#recent")
    return [
        " ".join(str(static.content) for static in row.query(Static))
        if row.children
        else str(row.content)
        if isinstance(row, Static)
        else ""
        for row in card.children
    ]


def heatmap(screen: HomeScreen) -> list[list[str]]:
    """The heatmap's rows, its header first."""
    grid = screen.query_one("#heatmap")
    cells = [str(static.content) for static in grid.query(Static)]
    width = int(grid.styles.grid_size_columns)
    return [cells[i : i + width] for i in range(0, len(cells), width)]


async def test_home_shows_the_trees_figures_and_its_heatmap(isolated: Path) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        home = app.screen
        assert isinstance(home, HomeScreen)

        assert figures(home) == {
            "COVERAGE": ("11%", "translated, all locales"),
            "MESSAGES": ("24", "in the source, 2 files"),
            "FALLBACKS": ("0", "kept their source text"),
            "LAST RUN": ("—", "no run yet · ctrl+n"),
        }
        assert heatmap(home) == [
            ["", "auth/login.json", "common.json", "TOTAL"],
            ["fr French", "—", "18%", "3/26"],
        ]
        assert not home.query_one("#banner").display
        assert app.fallbacks == 0


async def test_a_recorded_fallback_shows_in_its_cell_and_the_banner(
    isolated: Path, gateway: FakeGateway
) -> None:
    await fallen(isolated, gateway, "app.welcome")
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        home = app.screen
        assert isinstance(home, HomeScreen)

        assert figures(home)["FALLBACKS"] == ("1", "the last run left 1")
        assert home.query_one(".kpi-value.-warning")
        row = heatmap(home)[1]
        assert "◐" not in row[1]
        assert row[2].endswith("◐ 1")
        banner = home.query_one("#banner-text", Static)
        assert home.query_one("#banner").display
        assert str(banner.content) == "1 fallback kept its source text"
        assert app.fallbacks == 1

        await pilot.press("v")
        await settle(pilot)
        assert app.current_mode == "review"


@pytest.mark.parametrize("size", [(160, 45), (80, 24)])
async def test_with_no_tree_home_says_how_to_set_one_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, size: tuple[int, int]
) -> None:
    project = tmp_path / "empty"
    project.mkdir()
    monkeypatch.chdir(project)
    app = tui(project)
    async with app.run_test(size=size) as pilot:
        await settle(pilot)
        home = app.screen
        assert isinstance(home, HomeScreen)

        empty = home.query_one("#home-empty", Static)
        assert empty.display
        assert str(empty.content) == "No locale tree found here · ctrl+n to set one up"
        assert not home.query_one("#home").display


async def test_accepting_in_review_clears_the_sidebars_count(
    isolated: Path, gateway: FakeGateway
) -> None:
    await fallen(isolated, gateway, "app.welcome")
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        assert app.fallbacks == 1
        await pilot.press("v")
        await settle(pilot)

        await pilot.press("a")
        await settle(pilot)

        assert app.fallbacks == 0


async def test_home_shows_the_last_run_and_the_recent_ones(isolated: Path) -> None:
    await ran(
        a_run(timedelta(days=2), translated=4),
        a_run(timedelta(hours=3), ResultStatus.WRITTEN, ResultStatus.FAILED, targets=("de",)),
        a_run(timedelta(hours=2), targets=("ar", "de"), translated=12, fallbacks=2),
        a_run(timedelta(minutes=5), kind=RunKind.RETRY, translated=2, took=timedelta(seconds=67)),
    )
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        home = app.screen
        assert isinstance(home, HomeScreen)

        assert figures(home)["LAST RUN"] == ("1m07s", "5m ago · 1 written")
        assert str(home.query_one(".kpi-trend", Static).content) == "▂█▅▂"  # 4, 20, 12, 2 messages
        assert figures(home)["FALLBACKS"][1] == "the last run left 0"
        assert recent(home)[:6] == [
            "● fr · retry · 2 messages 5m ago",
            "openai:fake-model · 1 written",
            "◐ ar de · 1 job 2h ago",
            "openai:fake-model · 1 written",
            "✕ de · 2 jobs 3h ago",
            "openai:fake-model · 1 written · 1 failed",
        ]


async def test_runs_on_another_tree_are_not_home_s(isolated: Path) -> None:
    other = a_run(timedelta(minutes=5))
    await ran(dataclasses.replace(other, tree="elsewhere/en"))
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        home = app.screen
        assert isinstance(home, HomeScreen)

        assert figures(home)["LAST RUN"] == ("—", "no run yet · ctrl+n")
        assert recent(home) == ["Runs show here · ctrl+n"]
