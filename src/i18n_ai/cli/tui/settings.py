from pathlib import Path

from rich.markup import escape
from textual import on
from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.theme import Theme
from textual.widgets import OptionList, Static
from textual.widgets.option_list import Option

from ...runtime.answers import state_directory
from ...runtime.settings import Settings, variable
from ...runtime.theme import NAMES
from .kit.shell import ShellScreen
from .kit.widgets import Card

# A run default: its label and how its value reads
DEFAULTS = {
    "model": "Model",
    "batch_size": "Batch size",
    "concurrency": "Concurrency",
    "max_attempts": "Attempts",
}
NO_MODEL = "none · pick one with --model"
# What i18n-ai keeps in its state directory, and what each is
KEPT = (
    ("answers.json", "the interactive mode's last answers"),
    ("runs", "the runs, a file per project"),
    ("shell_history", "the shell's history"),
    ("tui.json", "the theme picked last"),
)


class SettingsScreen(ShellScreen[None]):
    """The run defaults, each with where it came from and how to change it; the theme, to pick;
    and where i18n-ai keeps what it remembers."""

    DEFAULT_CSS = """
    SettingsScreen #settings-page { height: 1fr; }
    SettingsScreen #themes { height: auto; }
    """
    SECTION = "settings"
    AUTO_FOCUS = "#themes"

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self._settings = settings

    def body(self) -> ComposeResult:
        with VerticalScroll(id="settings-page"):
            with Card(title="Run defaults"):
                yield Static(self._defaults(), id="defaults")
            with Card(title="Theme"):
                yield OptionList(id="themes", compact=True)
            with Card(title="Kept in"):
                yield Static(self._kept(), id="kept")

    def on_mount(self) -> None:
        self._themes()
        self.app.theme_changed_signal.subscribe(self, self._theme_changed)

    def on_screen_resume(self) -> None:
        # A run or a theme picked since may have added to the state directory
        self.query_one("#kept", Static).update(self._kept())

    def _theme_changed(self, _: Theme) -> None:
        self._themes()

    def _themes(self) -> None:
        look = self.shell.look
        themes = self.query_one("#themes", OptionList)
        highlighted = themes.highlighted
        themes.set_options(
            Option(f"{'●' if name == look else '○'} {name}", id=name) for name in NAMES
        )
        themes.highlighted = NAMES.index(look) if highlighted is None else highlighted

    @on(OptionList.OptionSelected, "#themes")
    def _picked(self, event: OptionList.OptionSelected) -> None:
        event.stop()
        self.shell.use_theme(str(event.option_id))

    def _defaults(self) -> str:
        generation = self._settings.generation
        values = {
            name: NO_MODEL if (value := getattr(generation, name)) is None else str(value)
            for name in DEFAULTS
        }
        width = max(map(len, values.values()))
        lines = []
        for name, label in DEFAULTS.items():
            shown = escape(values[name].ljust(width))
            source = self._settings.sources[name]
            lines.append(
                f"{label:<12} [b]{shown}[/b]  [$text-muted]{source:<12}[/] {variable(name)}"
            )
        lines.append("")
        lines.append("[$text-muted]Set them in the environment or in the project's .env.[/]")
        return "\n".join(lines)

    def _kept(self) -> str:
        directory = state_directory()
        lines = [f"[b]{escape(_shown(directory))}[/b]", ""]
        for name, what in KEPT:
            path = directory / name
            if path.is_dir():
                projects = len(list(path.glob("*.jsonl")))
                state = f"{projects} project{'' if projects == 1 else 's'}"
            else:
                state = "kept" if path.is_file() else "not yet"
            lines.append(f"{name:<14} [$text-muted]{state:<11}[/] {what}")
        return "\n".join(lines)


def _shown(path: Path) -> str:
    """`path` with `~` for the home directory, its separators `/`."""
    try:
        return "~/" + path.relative_to(Path.home()).as_posix()
    except ValueError:
        return path.as_posix()
