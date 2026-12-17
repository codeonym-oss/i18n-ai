"""The Providers page: every provider with its package and key, the highlighted one's models,
and the keys given and removed through the system keyring (in memory here)."""

from pathlib import Path

import pytest
from textual.pilot import Pilot
from textual.widgets import DataTable, Input, Static

from i18n_ai.cli.tui.confirm import ConfirmScreen
from i18n_ai.cli.tui.providers import ProvidersScreen
from support.fakes import MemoryKeyring
from support.tui import drawn, settle, tui


async def opened(pilot: Pilot[None]) -> ProvidersScreen:
    """The Providers page, from the palette, the cursor on openai."""
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press(*"providers", "enter")
    await settle(pilot)
    screen = pilot.app.screen
    assert isinstance(screen, ProvidersScreen)
    table = screen.query_one(DataTable)
    table.move_cursor(row=table.get_row_index("openai"))
    await settle(pilot)
    return screen


def text(screen: ProvidersScreen, selector: str) -> str:
    return str(screen.query_one(selector, Static).render())


async def test_the_page_lists_the_providers_and_the_highlighted_one_s_models(
    isolated: Path,
) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        table = screen.query_one(DataTable)
        assert table.row_count > 10
        assert "not set" in str(table.get_row("openai")[-1])
        assert "OPENAI_API_KEY" in text(screen, "#provider-detail")
        models = text(screen, "#models")
        assert "fake-model" in models
        assert "gpt-4.1-mini  recommended" in models


async def test_a_key_given_is_saved_in_the_keyring(isolated: Path, vault: MemoryKeyring) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)

        await pilot.press("k")
        key = screen.query_one("#key", Input)
        assert key.has_focus
        assert key.password
        await pilot.press(*"sk-test", "enter")
        await settle(pilot)

        assert "sk-test" in vault.passwords.values()
        assert "keyring" in str(screen.query_one(DataTable).get_row("openai")[3])
        assert not key.has_class("-asking")


async def test_escape_gives_no_key(isolated: Path, vault: MemoryKeyring) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)
        await pilot.press("k", *"sk-x", "escape")
        await settle(pilot)

        assert vault.passwords == {}
        assert not screen.query_one("#key", Input).has_class("-asking")


@pytest.mark.parametrize("answer", ["y", "n"])
async def test_removing_a_key_asks_first(isolated: Path, vault: MemoryKeyring, answer: str) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45)) as pilot:
        await settle(pilot)
        screen = await opened(pilot)
        await pilot.press("k", *"sk-test", "enter")
        await settle(pilot)

        await pilot.press("x")
        await drawn(pilot)
        assert isinstance(app.screen, ConfirmScreen)
        await pilot.press(answer)
        await settle(pilot)

        assert app.screen is screen
        assert bool(vault.passwords) is (answer == "n")


async def test_an_installed_provider_is_not_installed_again(isolated: Path) -> None:
    app = tui(isolated)
    async with app.run_test(size=(160, 45), notifications=True) as pilot:
        await settle(pilot)
        await opened(pilot)
        await pilot.press("i")
        await settle(pilot)

        notices = [str(notice.message) for notice in app._notifications]
        assert any("is installed already" in notice for notice in notices)
