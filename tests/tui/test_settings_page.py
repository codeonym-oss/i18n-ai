"""The Settings page: the run defaults and where each came from, the theme, and what i18n-ai
keeps in its state directory."""

from datetime import timedelta
from pathlib import Path

from textual.pilot import Pilot
from textual.widgets import OptionList, Static

from i18n_ai.cli.tui.settings import SettingsScreen
from i18n_ai.runtime.theme import load_theme
from support.tui import a_run, ran, settle, tui


async def opened(pilot: Pilot[None]) -> SettingsScreen:
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press(*"settings", "enter")
    await settle(pilot)
    screen = pilot.app.screen
    assert isinstance(screen, SettingsScreen)
    return screen


def text(screen: SettingsScreen, selector: str) -> str:
    return str(screen.query_one(selector, Static).render())


def line(screen: SettingsScreen, label: str) -> str:
    return next(row for row in text(screen, "#defaults").splitlines() if row.startswith(label))


def themes(screen: SettingsScreen) -> list[str]:
    options = screen.query_one("#themes", OptionList)
    return [str(options.get_option_at_index(i).prompt) for i in range(options.option_count)]


async def test_each_default_shows_its_value_and_where_it_came_from(isolated: Path) -> None:
    async with tui(isolated, model="openai:gpt-4o-mini").run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        assert line(screen, "Model").split() == [
            "Model",
            "openai:gpt-4o-mini",
            "environment",
            "I18N_AI_MODEL",
        ]
        assert line(screen, "Batch size").split() == [
            "Batch",
            "size",
            "40",
            "default",
            "I18N_AI_BATCH_SIZE",
        ]


async def test_no_model_says_how_to_pick_one(isolated: Path) -> None:
    async with tui(isolated).run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        assert "none · pick one with --model" in line(screen, "Model")


async def test_picking_light_switches_the_theme_and_remembers_it(isolated: Path) -> None:
    async with tui(isolated).run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)
        assert themes(screen) == ["● dark", "○ light"]

        await pilot.press("down", "enter")
        await settle(pilot)

        assert pilot.app.theme == "aurora-light"
        assert load_theme() == "light"
        assert themes(screen) == ["○ dark", "● light"]


async def test_a_theme_switched_from_the_palette_moves_the_mark(isolated: Path) -> None:
    async with tui(isolated).run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        await pilot.press("ctrl+p")
        await settle(pilot)
        await pilot.press(*"theme", "enter")
        await settle(pilot)

        assert themes(screen) == ["○ dark", "● light"]


async def test_the_state_directory_lists_what_it_keeps(isolated: Path) -> None:
    await ran(a_run(timedelta(minutes=5)))
    async with tui(isolated).run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        kept = text(screen, "#kept")
        assert "runs           1 project" in kept
        assert "tui.json       not yet" in kept
