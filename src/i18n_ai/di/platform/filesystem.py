from pathlib import Path

from dishka import Provider, Scope, provide

from ...application.ports.locale import (
    IFallbackRecord,
    ILocaleStore,
    ILocaleTreeScanner,
    IProjectInspector,
    IRunHistory,
)
from ...infra.adapters.filesystem import (
    FileSystemFallbackRecord,
    FileSystemLocaleStore,
    FileSystemLocaleTreeScanner,
    FileSystemProjectInspector,
    JsonLinesRunHistory,
)
from ...runtime.answers import state_directory


class FileSystemProvider(Provider):
    """The locale trees on disk: finding them, and reading and writing their documents and
    their fallback record; the project around them, read for its i18n library; and the runs
    made in it, kept in i18n-ai's state directory."""

    scope = Scope.APP

    scanner = provide(FileSystemLocaleTreeScanner, provides=ILocaleTreeScanner)
    store = provide(FileSystemLocaleStore, provides=ILocaleStore)
    fallbacks = provide(FileSystemFallbackRecord, provides=IFallbackRecord)
    inspector = provide(FileSystemProjectInspector, provides=IProjectInspector)

    @provide
    def history(self) -> IRunHistory:
        return JsonLinesRunHistory(state_directory() / "runs", Path.cwd())
