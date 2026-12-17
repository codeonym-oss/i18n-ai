"""The History page: the project's runs, newest first, and the highlighted one's files."""

from datetime import timedelta
from pathlib import Path

from textual.pilot import Pilot
from textual.widgets import DataTable, Static

from i18n_ai.application.exports.locale import ResultStatus, RunKind
from i18n_ai.cli.tui.history import HistoryScreen
from support.tui import a_run, ran, settle, tui


async def opened(pilot: Pilot[None]) -> HistoryScreen:
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press(*"history", "enter")
    await settle(pilot)
    screen = pilot.app.screen
    assert isinstance(screen, HistoryScreen)
    return screen


def text(screen: HistoryScreen, selector: str) -> str:
    return str(screen.query_one(selector, Static).render())


async def test_the_page_lists_the_runs_newest_first(isolated: Path) -> None:
    await ran(
        a_run(timedelta(hours=3), ResultStatus.WRITTEN, ResultStatus.FAILED, targets=("de",)),
        a_run(timedelta(minutes=5), kind=RunKind.RETRY, translated=2, fallbacks=1),
    )
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        table = screen.query_one(DataTable)
        assert [table.get_row_at(row)[:2] for row in range(table.row_count)] == [
            ["5m ago", "fr · retry"],
            ["3h ago", "de"],
        ]
        assert "1 left as fallbacks" in text(screen, "#run-detail")

        await pilot.press("down")
        await settle(pilot)
        files = text(screen, "#run-files")
        assert "written" in files
        assert "failed" in files
        assert "no fallback" in text(screen, "#run-detail")


async def test_with_no_run_the_page_says_how_to_make_one(isolated: Path) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        assert screen.query_one("#history-empty").display
        assert not screen.query_one("#history-page").display


async def test_home_s_recent_runs_lead_to_the_page(isolated: Path) -> None:
    await ran(a_run(timedelta(minutes=5)))
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        await pilot.click("#recent")
        await settle(pilot)

        assert isinstance(app.screen, HistoryScreen)
