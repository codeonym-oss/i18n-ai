from datetime import UTC, datetime

from rich.markup import escape
from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Static

from ...application.exports.locale import ListRunsQuery, ResultStatus, RunKind, RunRecord
from ..rendering import outcome, took
from .kit.shell import ShellScreen
from .kit.spark import ago
from .kit.widgets import Card
from .refusals import REFUSALS

EMPTY = "No runs yet · ctrl+n"
TONES = {
    ResultStatus.WRITTEN: "$success",
    ResultStatus.PARTIAL: "$warning",
    ResultStatus.REFUSED: "$error",
    ResultStatus.FAILED: "$error",
}


class HistoryScreen(ShellScreen[None]):
    """The runs made in this project, newest first; beside the list, the highlighted one: its
    tree, model and times, and what became of each of its files."""

    DEFAULT_CSS = """
    HistoryScreen #history-page { height: 1fr; }
    HistoryScreen #runs { width: 1fr; height: 1fr; }
    HistoryScreen #run { width: 44; height: 1fr; margin-left: 1; }
    HistoryScreen.-narrow #history-page { layout: vertical; }
    HistoryScreen.-narrow #runs { height: 1fr; }
    HistoryScreen.-narrow #run { width: 1fr; height: auto; max-height: 50%; margin: 0; }
    HistoryScreen #history-empty { width: 1fr; height: 1fr; content-align: center middle; }
    """
    SECTION = "history"
    AUTO_FOCUS = "#runs"

    def __init__(self) -> None:
        super().__init__()
        self._runs: tuple[RunRecord, ...] = ()

    def body(self) -> ComposeResult:
        with Horizontal(id="history-page"):
            yield DataTable[str](id="runs", cursor_type="row")
            with Vertical(id="run"):
                with Card(title="Run", id="run-card"):
                    yield Static("", id="run-detail")
                with Card(title="Files", id="files-card"):
                    yield Static("", id="run-files")
        yield Static(EMPTY, id="history-empty")

    async def on_mount(self) -> None:
        table = self.query_one(DataTable)
        # The short columns first: a narrow terminal cuts the last ones
        for label, width in (
            ("When", 8),
            ("Targets", 12),
            ("Messages", 8),
            ("Took", 6),
            ("Model", 20),
            ("Files", 24),
        ):
            table.add_column(label, key=label, width=width)
        await self._load()

    async def on_screen_resume(self) -> None:
        # A run may have ended meanwhile
        await self._load()

    async def _load(self) -> None:
        try:
            self._runs = await self.shell.mediator.send(ListRunsQuery())
        except REFUSALS as error:
            self.notify(error.message, severity="error")
            self._runs = ()
        now = datetime.now(UTC)
        table = self.query_one(DataTable)
        row = table.cursor_row
        table.clear()
        for index, run in enumerate(self._runs):
            targets = " ".join(run.targets)
            if run.kind is RunKind.RETRY:
                targets = f"{targets} · retry"
            table.add_row(
                ago(run.finished, now),
                escape(targets),
                str(run.translated),
                took(run.duration),
                escape(run.model),
                outcome(run),
                key=str(index),
            )
        empty = not self._runs
        self.query_one("#history-page").display = not empty
        self.query_one("#history-empty").display = empty
        if not empty:
            table.move_cursor(row=min(max(row, 0), len(self._runs) - 1))
        self._detail()

    @on(DataTable.RowHighlighted)
    def _moved(self) -> None:
        self._detail()

    @property
    def highlighted(self) -> RunRecord | None:
        table = self.query_one(DataTable)
        if not self._runs or not 0 <= table.cursor_row < len(self._runs):
            return None
        return self._runs[table.cursor_row]

    def _detail(self) -> None:
        run = self.highlighted
        if run is None:
            return
        ended = ago(run.finished, datetime.now(UTC))
        source = run.source or "?"
        left = "no fallback"
        if run.fallbacks:
            left = f"[$warning]{run.fallbacks} left as fallbacks[/]"
        lines = [
            f"[b]{escape(run.tree)}[/]",
            f"{source} → {escape(' '.join(run.targets))} · {run.kind.value}",
            escape(run.model),
            f"ended {ended} · took {took(run.duration)}",
            f"{run.translated} translated · {left}",
        ]
        self.query_one("#run-detail", Static).update("\n".join(lines))
        files = [
            f"[{TONES[file.status]}]{file.status.value:<8}[/] {escape(file.target or '·'):<6} "
            f"{escape(file.file)} [$text-muted]{file.translated}+{file.reused}[/]"
            for file in run.files
        ]
        self.query_one("#run-files", Static).update(
            "\n".join(files) or "[$text-muted]No file to do.[/]"
        )
        self.query_one("#files-card", Card).border_subtitle = "translated+reused"
