"""What the shell completes after an option: i18n-ai's own values, from the same queries the
prompts and the TUI send. Each is fetched once a session, off the typing thread; a source that
fails gives nothing, since completion never shows an error."""

import asyncio
import logging
import os
from collections.abc import Callable, Coroutine
from dataclasses import dataclass
from typing import Any

from mediary.cqrs import Query
from rich.console import Console

from ...application.exports.locale import ListLocalesQuery, ListPresetsQuery
from ...application.exports.provider import ListModelsQuery, ListProvidersQuery
from ...di import Bootstrap
from ...runtime.settings import Settings

logger = logging.getLogger(__name__)

Send = Callable[[Query[Any]], Coroutine[Any, Any, Any]]


@dataclass(frozen=True)
class Value:
    """A value to offer, and what it is: `fr` and `French`."""

    text: str
    meta: str = ""


def bootstrapped(settings: Settings) -> Send:
    """Send each query through an app of its own, as a command does."""

    async def send(query: Query[Any]) -> Any:
        async with Bootstrap(settings, Console(quiet=True)) as app:
            return await app.mediator.send(query)

    return send


class Values:
    def __init__(self, send: Send) -> None:
        self._send = send
        self._cache: dict[object, tuple[Value, ...]] = {}

    def locales(self) -> tuple[Value, ...]:
        """CLDR's locales, the ones websites ship most first."""
        return self._fetched(
            ListLocalesQuery(), lambda found: tuple(Value(v.code, v.name) for v in found)
        )

    def presets(self) -> tuple[Value, ...]:
        return self._fetched(
            ListPresetsQuery(), lambda found: tuple(Value(v.name, v.library) for v in found)
        )

    def providers(self) -> tuple[Value, ...]:
        def shown(found: Any) -> tuple[Value, ...]:
            return tuple(
                Value(v.name, ", ".join(_ready(v.installed, v.key, v.key_set))) for v in found
            )

        return self._fetched(ListProvidersQuery(), shown)

    def models(self, provider: str) -> tuple[Value, ...]:
        """The provider's models: from its API when it can be reached, else the recommended."""
        return self._fetched(
            ListModelsQuery(provider),
            lambda found: tuple(
                Value(m.id, "recommended" if m.recommended else "") for m in found.models
            ),
        )

    def _fetched(
        self, query: Query[Any], shown: Callable[[Any], tuple[Value, ...]]
    ) -> tuple[Value, ...]:
        if query not in self._cache:
            try:
                self._cache[query] = shown(asyncio.run(self._send(query)))
            except Exception as error:  # completion never fails: no values, and why in -v
                logger.info("%s gave nothing to complete: %s", type(query).__name__, error)
                self._cache[query] = ()
        return self._cache[query]


def _ready(installed: bool, key: str | None, key_set: bool) -> list[str]:
    parts = ["installed" if installed else "not installed"]
    if key is not None:
        parts.append("key set" if key_set else "no key")
    return parts


def paths(typed: str) -> tuple[Value, ...]:
    """The files and directories that start with `typed`, relative to the working directory;
    a directory ends in `/`. Hidden ones only when `typed`'s last part starts with a dot."""
    folder, slash, name = typed.rpartition("/")
    prefix = folder + slash
    try:
        entries = sorted(os.scandir(prefix or "."), key=lambda entry: entry.name)
    except OSError:
        return ()
    found: list[Value] = []
    for entry in entries:
        hidden = entry.name.startswith(".") and not name.startswith(".")
        if hidden or not entry.name.startswith(name):
            continue
        try:
            directory = entry.is_dir()
        except OSError:
            directory = False
        found.append(Value(f"{prefix}{entry.name}{'/' if directory else ''}"))
    return tuple(found)
