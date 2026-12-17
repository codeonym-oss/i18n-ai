"""Every generation and every retry goes to the project's run history, whichever mode sent it;
a refusal, which runs nothing, does not."""

from pathlib import Path, PurePosixPath

import pytest
from mediary import Mediator
from rich.console import Console

from i18n_ai.application.exports.locale import (
    GenerateLocalesCommand,
    GenerationOptions,
    ListRunsQuery,
    RetryFallbacksCommand,
    RunKind,
)
from i18n_ai.application.ports.locale import MessageRef, TreeRequest
from i18n_ai.application.ports.progress import ResultStatus
from i18n_ai.di.container import build_container
from i18n_ai.di.messaging import build_mediator
from i18n_ai.domain.exports.locale import KeyPath, LocaleCode, SourceLocaleUnknown
from i18n_ai.domain.exports.provider import ModelSpec
from support.fakes import FakeGateway, FakeModel

MODEL = ModelSpec("openai:fake-model")
WELCOME = KeyPath(("app", "welcome"))


class Stubborn(FakeGateway):
    """Loses `{{name}}` in every translation, so its messages fall back."""

    async def translate(self, batch):  # type: ignore[no-untyped-def]
        answers = await super().translate(batch)
        return {key: text.replace("{{name}}", "") for key, text in answers.items()}


async def send(gateway: FakeGateway, request):  # type: ignore[no-untyped-def]
    container = build_container(build_mediator(), Console(quiet=True), FakeModel(gateway))
    async with container() as scope:
        result = await (await scope.get(Mediator)).send(request)
    await container.close()
    return result


@pytest.fixture(autouse=True)
def project(monkeypatch: pytest.MonkeyPatch, examples: Path) -> Path:
    """The history is the working directory's: the examples' copy."""
    monkeypatch.chdir(examples)
    return examples


async def test_a_generation_is_recorded(examples: Path) -> None:
    locales = examples / "i18next" / "locales"
    tree = TreeRequest(locales / "en")

    await send(FakeGateway(), GenerateLocalesCommand(tree, (LocaleCode("de"),), MODEL))

    (run,) = await send(FakeGateway(), ListRunsQuery())
    assert run.kind is RunKind.GENERATE
    assert run.tree == str(locales)  # the tree's root, not the source folder named
    assert run.source == "en"
    assert run.targets == ("de",)
    assert run.model == "openai:fake-model"
    assert run.counts()[ResultStatus.WRITTEN] == 2
    assert run.counts()[ResultStatus.IGNORED] == 1  # meta.json is data
    assert run.translated > 0
    assert run.fallbacks == 0
    assert run.finished >= run.started


async def test_the_runs_come_newest_first_with_their_fallbacks(examples: Path) -> None:
    locales = examples / "i18next" / "locales"
    only_common = TreeRequest(locales / "en", include=("common.json",))
    options = GenerationOptions(max_attempts=2)
    await send(Stubborn(), GenerateLocalesCommand(only_common, (LocaleCode("it"),), MODEL, options))
    welcome = MessageRef(PurePosixPath("common.json"), LocaleCode("it"), WELCOME)

    await send(FakeGateway(), RetryFallbacksCommand(TreeRequest(locales / "en"), MODEL, (welcome,)))

    retry, generation = await send(FakeGateway(), ListRunsQuery())
    assert generation.kind is RunKind.GENERATE
    assert generation.fallbacks == 1
    assert generation.counts()[ResultStatus.PARTIAL] == 1
    assert retry.kind is RunKind.RETRY
    assert retry.targets == ("it",)
    assert retry.fallbacks == 0
    assert retry.ok


async def test_a_refusal_records_nothing(examples: Path) -> None:
    tree = TreeRequest(examples / "i18next" / "locales", source=LocaleCode("xx"))
    with pytest.raises(SourceLocaleUnknown):
        await send(
            FakeGateway(),
            GenerateLocalesCommand(tree, (LocaleCode("de"),), MODEL, GenerationOptions()),
        )
    assert await send(FakeGateway(), ListRunsQuery()) == ()
