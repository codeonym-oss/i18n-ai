"""The screens as they look, as SVG under `__snapshots__/`: a change in how one looks fails
here until `--snapshot-update` writes it again, after a look at the new SVG."""

from collections.abc import Awaitable, Callable
from datetime import timedelta
from pathlib import Path

import pytest
from textual.pilot import Pilot

from i18n_ai.application.exports.locale import (
    FileResult,
    GenerationReceipt,
    JobDone,
    JobRetrying,
    JobStarted,
    ResultStatus,
    RunRecord,
    RunStarted,
)
from i18n_ai.cli.tui.run import RunScreen
from i18n_ai.domain.exports.locale import KeyPath, Violation, ViolationCode
from support.fakes import FakeGateway
from support.tui import (
    Snap,
    a_run,
    fallen,
    on_cell,
    pick,
    planning,
    post,
    ran,
    ready,
    scripted,
    settle,
    tui,
)

SIZES = [(160, 45), (80, 24)]


async def to_targets(pilot: Pilot[None]) -> None:
    await pilot.press("ctrl+n")
    await settle(pilot)


async def to_tree(pilot: Pilot[None]) -> None:
    await to_targets(pilot)
    await pilot.click("#step-tree")
    await settle(pilot)


async def to_model(pilot: Pilot[None]) -> None:
    await to_targets(pilot)
    await pilot.click("#step-model")
    await pick(pilot, "#provider", "openai")
    await pick(pilot, "#model", "fake-model")


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_home(isolated: Path, snap: Snap, size: tuple[int, int]) -> None:
    await snap(tui(isolated), size)


def runs() -> tuple[RunRecord, ...]:
    """Four runs ending at times relative to now, all within a day: an older one would show its
    weekday. Made when the test runs, not when it is collected, a suite taking minutes."""
    return (
        a_run(timedelta(hours=20), translated=4),
        a_run(timedelta(hours=3), ResultStatus.WRITTEN, ResultStatus.FAILED, targets=("de",)),
        a_run(timedelta(hours=2), targets=("ar", "de"), translated=12),
        a_run(timedelta(minutes=5), translated=3, fallbacks=1, took=timedelta(seconds=67)),
    )


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_home_with_a_fallback(
    isolated: Path, snap: Snap, gateway: FakeGateway, size: tuple[int, int]
) -> None:
    """After runs at fixed times, the last leaving a fallback: the generation's own record
    would take a time of its own."""
    await fallen(isolated, gateway, "app.welcome")
    await ran(*runs())
    await snap(tui(isolated), size)


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
@pytest.mark.parametrize("step", [to_tree, to_targets, to_model], ids=["tree", "targets", "model"])
async def test_setup(
    isolated: Path,
    snap: Snap,
    size: tuple[int, int],
    step: Callable[[Pilot[None]], Awaitable[None]],
) -> None:
    await snap(tui(isolated), size, step)


async def to_plan(pilot: Pilot[None]) -> None:
    """The plan into fr and de, auth/login.json → de off, on the cell with a fallback."""
    await to_targets(pilot)
    await ready(pilot, "de")
    plan = await planning(pilot)
    await on_cell(pilot, plan, 0, 1, "space")
    await on_cell(pilot, plan, 1, 0, "left")


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_plan(
    isolated: Path, snap: Snap, size: tuple[int, int], vault: object, gateway: FakeGateway
) -> None:
    await fallen(isolated, gateway, "app.welcome")
    await snap(tui(isolated), size, to_plan)


async def to_plan_scrolled(pilot: Pilot[None]) -> None:
    """The plan into five locales, on the last one: the headers and the files stay."""
    await to_targets(pilot)
    await ready(pilot, "de", "es", "it", "ja")
    await planning(pilot)
    for key in ("right", "right", "right", "right", "down"):
        await pilot.press(key)


async def test_plan_scrolled(isolated: Path, snap: Snap, vault: object) -> None:
    await snap(tui(isolated), (80, 24), to_plan_scrolled)


def welcome() -> Violation:
    message = "the placeholders differ: missing {{name}}"
    return Violation("u1", KeyPath(("app", "welcome")), ViolationCode.PLACEHOLDERS, message)


async def to_run(pilot: Pilot[None]) -> None:
    """A run into fr and de, mid-way: one job written, one retrying, one partial, one waiting."""
    run, times = await scripted(pilot, "fr", "de")
    project = pilot.app.project  # type: ignore[attr-defined]
    times.append(42.0)
    login = project / "locales/fr/auth/login.json"
    common = project / "locales/de/common.json"
    await post(
        pilot,
        run,
        RunStarted(4),
        JobStarted("auth/login.json", "fr"),
        JobStarted("common.json", "fr"),
        JobStarted("common.json", "de"),
        JobDone(FileResult("auth/login.json", "fr", login, ResultStatus.WRITTEN, 10, 0)),
        JobRetrying("common.json", "fr", 1, 2, 3),
        JobDone(
            FileResult(
                "common.json", "de", common, ResultStatus.PARTIAL, 14, 0, failures=(welcome(),)
            )
        ),
    )


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_run(isolated: Path, snap: Snap, size: tuple[int, int]) -> None:
    await snap(tui(isolated), size, to_run, notifications=True)


async def to_run_ended(pilot: Pilot[None]) -> None:
    """The run of `to_run`, over: its receipt."""
    await to_run(pilot)
    run = pilot.app.screen
    assert isinstance(run, RunScreen)
    project = pilot.app.project  # type: ignore[attr-defined]
    results = (
        FileResult(
            "auth/login.json",
            "fr",
            project / "locales/fr/auth/login.json",
            ResultStatus.WRITTEN,
            10,
            0,
        ),
        FileResult(
            "common.json", "fr", project / "locales/fr/common.json", ResultStatus.WRITTEN, 13, 3
        ),
        FileResult(
            "auth/login.json",
            "de",
            project / "locales/de/auth/login.json",
            ResultStatus.WRITTEN,
            9,
            0,
        ),
        FileResult(
            "common.json",
            "de",
            project / "locales/de/common.json",
            ResultStatus.PARTIAL,
            14,
            0,
            failures=(welcome(),),
        ),
    )
    await post(pilot, run, *(JobDone(result) for result in results[1:3]))
    again = "i18n-ai generate locales -t fr,de -m openai:fake-model"
    run.show_receipt(GenerationReceipt("openai:fake-model", results), again, None, lambda: None, 1)
    await pilot.pause()


async def test_run_ended(isolated: Path, snap: Snap) -> None:
    await snap(tui(isolated), (160, 45), to_run_ended, notifications=True)


async def test_a_small_terminal(isolated: Path, snap: Snap) -> None:
    await snap(tui(isolated), (70, 20))


async def to_review(pilot: Pilot[None]) -> None:
    """The review of two fallbacks, the first marked."""
    await pilot.press("v")
    await settle(pilot)
    await pilot.press("space")
    await settle(pilot)


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_review(
    isolated: Path, snap: Snap, size: tuple[int, int], gateway: FakeGateway
) -> None:
    await fallen(isolated, gateway, "app.welcome", "cart.total")
    await snap(tui(isolated), size, to_review)


async def to_palette(pilot: Pilot[None]) -> None:
    """The palette on Home, searching for "o"."""
    await settle(pilot)
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press("o")
    await settle(pilot)


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_palette(isolated: Path, snap: Snap, size: tuple[int, int]) -> None:
    await snap(tui(isolated), size, to_palette)


async def to_providers(pilot: Pilot[None]) -> None:
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press(*"providers", "enter")
    await settle(pilot)


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_providers(isolated: Path, snap: Snap, size: tuple[int, int]) -> None:
    await snap(tui(isolated), size, to_providers)


async def to_history(pilot: Pilot[None]) -> None:
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press(*"history", "enter")
    await settle(pilot)


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_history(isolated: Path, snap: Snap, size: tuple[int, int]) -> None:
    await ran(*runs())
    await snap(tui(isolated), size, to_history)


async def to_settings(pilot: Pilot[None]) -> None:
    await pilot.press("ctrl+p")
    await settle(pilot)
    await pilot.press(*"settings", "enter")
    await settle(pilot)


@pytest.mark.parametrize("size", SIZES, ids=["160x45", "80x24"])
async def test_settings(
    isolated: Path, snap: Snap, size: tuple[int, int], state: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With a model from the environment and a run kept; the state directory under a home of
    its own, so that the picture shows the same path on every machine."""
    for home in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(home, str(state.parent))
    await ran(*runs())
    await snap(tui(isolated, model="openai:gpt-4o-mini"), size, to_settings)


async def to_home(pilot: Pilot[None]) -> None:
    """Home as it opens."""


@pytest.mark.parametrize(
    "step",
    [to_home, to_targets, to_plan, to_run, to_review],
    ids=["home", "setup", "plan", "run", "review"],
)
async def test_light(
    isolated: Path,
    snap: Snap,
    gateway: FakeGateway,
    monkeypatch: pytest.MonkeyPatch,
    step: Callable[[Pilot[None]], Awaitable[None]],
) -> None:
    """Each screen in the light theme, with fallbacks for the plan and the review to show."""
    monkeypatch.setenv("I18N_AI_THEME", "light")
    await fallen(isolated, gateway, "app.welcome", "cart.total")
    await snap(tui(isolated), (160, 45), step, notifications=step is to_run)
