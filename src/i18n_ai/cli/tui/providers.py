from mediary import Mediator
from rich.markup import escape
from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.content import Content
from textual.widgets import DataTable, Input, Static

from ...application.exports.provider import (
    InstallProviderCommand,
    ListModelsQuery,
    ListProvidersQuery,
    ProviderView,
    RemoveProviderKeyCommand,
    SetProviderKeyCommand,
)
from ..rendering import SOURCES
from .confirm import ConfirmScreen
from .kit.shell import ShellScreen
from .kit.widgets import Card
from .refusals import REFUSALS

MODELS_SHOWN = 12


class ProvidersScreen(ShellScreen[None]):
    """Every provider LangChain integrates: whether its package is installed, its API key and
    where that comes from; beside the list, the highlighted one's models. It installs a
    provider, saves its key in the system keyring, or removes the key from there."""

    DEFAULT_CSS = """
    ProvidersScreen #providers-page { height: 1fr; }
    ProvidersScreen #providers { width: 1fr; height: 1fr; }
    ProvidersScreen #provider { width: 46; height: 1fr; margin-left: 1; }
    ProvidersScreen.-narrow #providers-page { layout: vertical; }
    ProvidersScreen.-narrow #provider { width: 1fr; height: auto; margin: 0; }
    ProvidersScreen #key { display: none; }
    ProvidersScreen #key.-asking { display: block; }
    ProvidersScreen .muted { color: $text-muted; }
    """
    BINDINGS = [
        Binding("i", "install", "Install"),
        Binding("k", "give_key", "Give a key"),
        Binding("x", "remove_key", "Remove the key"),
    ]
    SECTION = "providers"
    AUTO_FOCUS = "#providers"

    def __init__(self, mediator: Mediator) -> None:
        super().__init__()
        self._mediator = mediator
        self._providers: tuple[ProviderView, ...] = ()

    def body(self) -> ComposeResult:
        with Horizontal(id="providers-page"):
            yield DataTable[str | Content](id="providers", cursor_type="row")
            with Vertical(id="provider"):
                with Card(title="Provider", id="provider-card"):
                    yield Static("", id="provider-detail")
                    yield Input(
                        id="key", password=True, compact=True, placeholder="The API key · enter"
                    )
                with Card(title="Models", id="models-card"):
                    yield Static("", id="models")

    async def on_mount(self) -> None:
        await self._load()

    async def on_screen_resume(self) -> None:
        # A run's setup may have installed a provider or saved a key meanwhile
        await self._load()

    async def _load(self) -> None:
        """The providers as they are now."""
        try:
            self._providers = await self._mediator.send(ListProvidersQuery())
        except REFUSALS as error:
            self.notify(error.message, severity="error")
            self._providers = ()
        self._fill()

    def _fit(self, width: int, height: int) -> None:
        narrow = self.has_class("-narrow")
        super()._fit(width, height)
        if self._providers and narrow != self.has_class("-narrow"):
            self._fill()

    def _fill(self) -> None:
        """The table, the cursor kept on the same provider. Narrow, the package is left to the
        detail. The widths are set: a table refilled after a resize does not measure again."""
        current = self.highlighted
        table = self.query_one(DataTable)
        table.clear(columns=True)
        wide = not self.has_class("-narrow")
        name = max((len(provider.name) for provider in self._providers), default=8)
        package = max((len(provider.package) for provider in self._providers), default=7)
        columns = [("Provider", name), ("Package", package), ("Installed", 9), ("Key", 16)]
        for label, width in columns if wide else [columns[0], *columns[2:]]:
            table.add_column(label, key=label, width=width)
        for provider in self._providers:
            installed = "[$success]✓[/]" if provider.installed else "[$text-muted]—[/]"
            cells: list[str | Content] = [
                provider.name,
                Content.from_markup(installed),
                Content.from_markup(_key(provider)),
            ]
            if wide:
                cells.insert(1, provider.package)
            table.add_row(*cells, key=provider.name)
        names = [provider.name for provider in self._providers]
        if current is not None and current.name in names:
            table.move_cursor(row=names.index(current.name))
        self._detail()

    @property
    def highlighted(self) -> ProviderView | None:
        table = self.query_one(DataTable)
        if not self._providers or not 0 <= table.cursor_row < len(self._providers):
            return None
        return self._providers[table.cursor_row]

    @on(DataTable.RowHighlighted)
    def _moved(self) -> None:
        self._detail()

    def _detail(self) -> None:
        provider = self.highlighted
        detail = self.query_one("#provider-detail", Static)
        if provider is None:
            detail.update("No provider.")
            self.query_one("#models", Static).update("")
            return
        self.query_one("#provider-card", Card).border_title = provider.name
        installed = "installed" if provider.installed else "[$text-muted]not installed · i[/]"
        lines = [f"[b]{escape(provider.package)}[/] {installed}"]
        if provider.key is None:
            lines.append("[$text-muted]Takes no API key.[/]")
        else:
            lines.append(f"{provider.key}: {_key(provider)}")
            lines.append("[$text-muted]k gives a key, x removes it from the keyring[/]")
        detail.update("\n".join(lines))
        self._models(provider.name)

    @work(exclusive=True, group="models")
    async def _models(self, provider: str) -> None:
        models = self.query_one("#models", Static)
        models.update("[$text-muted]Listing…[/]")
        try:
            listing = await self._mediator.send(ListModelsQuery(provider))
        except REFUSALS as error:
            models.update(f"[$error]{escape(error.message)}[/]")
            return
        lines = [
            f"{escape(model.id)}{'  [$text-muted]recommended[/]' if model.recommended else ''}"
            for model in listing.models[:MODELS_SHOWN]
        ]
        more = len(listing.models) - MODELS_SHOWN
        if more > 0:
            lines.append(f"[$text-muted]and {more} more[/]")
        if not listing.live and listing.problem:
            lines.append(f"[$warning]{escape(listing.problem)}: the recommended ones[/]")
        models.update("\n".join(lines) or "[$text-muted]No model listed.[/]")

    @work(exclusive=True, group="provider-action")
    async def action_install(self) -> None:
        provider = self.highlighted
        if provider is None:
            return
        if provider.installed:
            self.notify(f"{provider.package} is installed already.")
            return
        self.notify(f"Installing {provider.package}…")
        try:
            receipt = await self._mediator.send(InstallProviderCommand(provider.name))
        except REFUSALS as error:
            self.notify(error.message, severity="error")
            return
        self.notify(f"{receipt.package} installed.")
        await self._load()

    def action_give_key(self) -> None:
        provider = self.highlighted
        if provider is None or provider.key is None:
            self.notify("This provider takes no API key.", severity="warning")
            return
        key = self.query_one("#key", Input)
        key.value = ""
        key.add_class("-asking")
        key.focus()

    @on(Input.Submitted, "#key")
    async def _key_given(self, event: Input.Submitted) -> None:
        event.stop()
        provider = self.highlighted
        key = self.query_one("#key", Input)
        value, key.value = key.value.strip(), ""
        key.remove_class("-asking")
        self.query_one(DataTable).focus()
        if provider is None or not value:
            return
        try:
            receipt = await self._mediator.send(SetProviderKeyCommand(provider.name, value, True))
        except REFUSALS as error:
            self.notify(error.message, severity="error")
            return
        if receipt.saved:
            self.notify(f"{receipt.variable} saved in the system keyring.")
        else:
            self.notify(f"{receipt.variable} is used until i18n-ai quits: {receipt.problem}.")
        await self._load()

    def key_escape(self) -> None:
        key = self.query_one("#key", Input)
        if key.has_class("-asking"):
            key.value = ""
            key.remove_class("-asking")
            self.query_one(DataTable).focus()

    @work(exclusive=True, group="provider-action")
    async def action_remove_key(self) -> None:
        provider = self.highlighted
        if provider is None or provider.key is None:
            return
        question = f"Remove {provider.key} from the system keyring?"
        if not await self.app.push_screen_wait(ConfirmScreen(question)):
            return
        try:
            removal = await self._mediator.send(RemoveProviderKeyCommand(provider.name))
        except REFUSALS as error:
            self.notify(error.message, severity="error")
            return
        if not removal.removed:
            self.notify(f"The keyring held no {removal.variable}.")
        elif removal.source is not None:
            where = SOURCES.get(removal.source, str(removal.source))
            self.notify(f"{removal.variable} removed; it still comes from {where}.")
        else:
            self.notify(f"{removal.variable} removed from the system keyring.")
        await self._load()


def _key(provider: ProviderView) -> str:
    if provider.key is None:
        return "[$text-muted]none needed[/]"
    if provider.key_source is None:
        return "[$warning]not set[/]"
    return f"[$success]✓[/] {SOURCES.get(provider.key_source, str(provider.key_source))}"
