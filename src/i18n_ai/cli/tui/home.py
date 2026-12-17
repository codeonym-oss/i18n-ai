from datetime import UTC, datetime
from pathlib import Path

from rich.markup import escape
from textual import events, on, work
from textual.app import ComposeResult
from textual.containers import Grid, Horizontal, Vertical
from textual.content import Content
from textual.widget import Widget
from textual.widgets import Static

from ...application.exports.locale import (
    FallbackView,
    ListFallbacksQuery,
    ListRunsQuery,
    ResultStatus,
    RunKind,
    RunRecord,
    ScanLocaleTreeQuery,
    ScanReport,
    TargetFileView,
)
from ...domain.exports.locale import LocaleCode, SourceLocaleUnknown
from ..rendering import outcome, took
from .aurora import HEAT_STEPS
from .kit.heat import HeatCell, percent
from .kit.shell import ShellScreen
from .kit.spark import ago, sparkline
from .kit.widgets import Card, KpiTile
from .plan import count
from .refusals import REFUSALS

NO_TREE = "No locale tree found here · ctrl+n to set one up"
NO_SOURCE = "This tree does not tell its source locale · ctrl+n to pick it in a new run"
RECENT = 5  # the runs listed
TREND = 12  # the runs in the sparkline


class HomeScreen(ShellScreen[None]):
    """The tree at a glance, from its scan, its fallback record and the runs made on it: four
    figures, how much of each target file is translated, the recent runs, and the fallbacks
    waiting for a review."""

    DEFAULT_CSS = """
    HomeScreen #home { height: auto; }
    HomeScreen #home-empty { width: 1fr; height: 1fr; content-align: center middle; }
    HomeScreen #kpis { grid-size: 4; grid-gutter: 0 1; grid-rows: auto; height: auto; }
    HomeScreen.-narrow #kpis { grid-size: 2; }
    HomeScreen #below { height: auto; }
    HomeScreen #coverage { width: 2fr; margin-top: 1; }
    HomeScreen #recent { width: 1fr; margin: 1 0 0 1; }
    HomeScreen.-narrow #below { layout: vertical; }
    HomeScreen.-narrow #coverage { width: 1fr; }
    HomeScreen.-narrow #recent { width: 1fr; margin: 1 0 0 0; }
    HomeScreen .run { height: 1; }
    HomeScreen .run-title { width: 1fr; }
    HomeScreen .run-when { width: auto; color: $text-muted; }
    HomeScreen .run-detail { color: $text-muted; padding-left: 2; }
    HomeScreen #heatmap { grid-gutter: 0 1; grid-rows: 1; height: auto; margin-top: 1; }
    HomeScreen .heat-head { color: $text-muted; }
    HomeScreen .heat-total { text-align: right; text-style: bold; }
    HomeScreen #legend { margin-top: 1; color: $text-muted; }
    HomeScreen #banner {
        height: 3; margin-top: 1; padding: 0 2; border: round $warning-border;
        background: $warning-surface;
    }
    HomeScreen #banner > Static { width: auto; height: 1; }
    HomeScreen #banner-glyph { color: $warning; padding-right: 2; }
    HomeScreen #banner-text { text-style: bold; }
    HomeScreen #banner-review { color: $warning; dock: right; }
    """
    SECTION = "home"

    def __init__(self) -> None:
        super().__init__()
        self._lit: str | None = None  # the file whose coverage is lit

    def body(self) -> ComposeResult:
        yield Static("", id="home-empty", markup=False)
        yield Vertical(id="home")
        with Horizontal(id="banner"):
            yield Static("◐", id="banner-glyph")
            yield Static("", id="banner-text")
            yield Static("Review [b]v[/b]", id="banner-review")

    def on_mount(self) -> None:
        self.watch(self.app, "locale_tree", self._tree_switched, init=False)
        self._empty(None)
        self.query_one("#banner").display = False

    def on_screen_resume(self) -> None:
        # Back from a run or a review, the record may have changed
        self._load()

    def _tree_switched(self) -> None:
        self._lit = None
        self._load()

    def spotlight(self, file: str) -> None:
        """The coverage with `file`'s column lit."""
        self._lit = file
        self._load()

    @work(exclusive=True, group="home")
    async def _load(self) -> None:
        request = self.shell.tree_request()
        if request is None:
            await self._show(None, (), (), NO_TREE)
            return
        mediator = self.shell.mediator
        try:
            first = await mediator.send(ScanLocaleTreeQuery(request))
            targets = tuple(LocaleCode(code) for code in first.existing if code != first.source)
            report = await mediator.send(ScanLocaleTreeQuery(request, targets))
            entries = (await mediator.send(ListFallbacksQuery(request))).entries
            runs = _on(report, await mediator.send(ListRunsQuery()))
        except SourceLocaleUnknown:
            await self._show(None, (), (), NO_SOURCE)
            return
        except REFUSALS as error:
            await self._show(None, (), (), error.message)
            return
        await self._show(report, entries, runs, None)

    async def _show(
        self,
        report: ScanReport | None,
        entries: tuple[FallbackView, ...],
        runs: tuple[RunRecord, ...],
        empty: str | None,
    ) -> None:
        self.shell.fallbacks = len(entries)
        self._empty(empty)
        home = self.query_one("#home")
        await home.remove_children()
        banner = self.query_one("#banner")
        banner.display = bool(entries)
        if report is None:
            return
        now = datetime.now(UTC)
        below = Horizontal(_coverage(report, entries, self._lit), _recent(runs, now), id="below")
        await home.mount_all([_figures(report, entries, runs, now), below])
        one = len(entries) == 1
        text = f"{count(len(entries), 'fallback')} kept {'its' if one else 'their'} source text"
        self.query_one("#banner-text", Static).update(text)

    def _empty(self, text: str | None) -> None:
        empty = self.query_one("#home-empty", Static)
        empty.display = text is not None
        empty.update(text or "")
        self.query_one("#home").display = text is None

    @on(events.Click, "#banner")
    def _review(self) -> None:
        self.shell.action_review()

    @on(events.Click, "#recent")
    def _history(self) -> None:
        self.shell.action_history()


def _on(report: ScanReport, runs: tuple[RunRecord, ...]) -> tuple[RunRecord, ...]:
    """The runs made on the tree of `report`, newest first: a run keeps its tree's root, and
    the runs are the project's, so a relative one is relative to where Home is too."""
    tree = report.root.resolve()
    return tuple(run for run in runs if Path(run.tree).resolve() == tree)


def _figures(
    report: ScanReport,
    entries: tuple[FallbackView, ...],
    runs: tuple[RunRecord, ...],
    now: datetime,
) -> Grid:
    cells = [cell for target in report.targets for cell in target.files]
    done = sum(cell.reusable for cell in cells)
    total = done + sum(cell.to_translate for cell in cells)
    files = report.qualified
    fallbacks = f"the last run left {runs[0].fallbacks}" if runs else "kept their source text"
    return Grid(
        KpiTile(
            "COVERAGE",
            f"{percent(done, total)}%" if total else "—",
            "translated, all locales",
        ),
        KpiTile(
            "MESSAGES",
            str(sum(file.messages for file in files)),
            f"in the source, {count(len(files), 'file')}",
        ),
        KpiTile("FALLBACKS", str(len(entries)), fallbacks, tone="warning" if entries else ""),
        _last_run(runs, now),
        id="kpis",
    )


def _last_run(runs: tuple[RunRecord, ...], now: datetime) -> KpiTile:
    """How long the last run took, when, and what it did; beside it, the messages translated
    by each of the last runs."""
    if not runs:
        return KpiTile("LAST RUN", "—", "no run yet · ctrl+n")
    last = runs[0]
    trend = sparkline([run.translated for run in reversed(runs[:TREND])])
    note = f"{ago(last.finished, now)} · {outcome(last)}"
    return KpiTile("LAST RUN", took(last.duration), note, trend=trend if len(runs) > 1 else "")


def _recent(runs: tuple[RunRecord, ...], now: datetime) -> Card:
    """The last runs: each its outcome's glyph, its targets and size, its model and outcome,
    and how long ago it ended."""
    rows: list[Widget] = []
    for run in runs[:RECENT]:
        glyph = _glyph(run)
        title = f"{glyph} [b]{escape(_targets(run))}[/] · {escape(_size(run))}"
        rows.append(
            Horizontal(
                Static(Content.from_markup(title), classes="run-title"),
                Static(ago(run.finished, now), classes="run-when"),
                classes="run",
            )
        )
        rows.append(Static(f"{run.model} · {outcome(run)}", classes="run-detail", markup=False))
    if not rows:
        rows.append(Static("Runs show here · ctrl+n", classes="run-detail"))
    card = Card(*rows, title="Recent runs", id="recent")
    more = f"{len(runs)} in all · " if len(runs) > RECENT else ""
    card.border_subtitle = f"{more}history →"
    return card


def _glyph(run: RunRecord) -> str:
    """● every file written, ◐ fallbacks or a partial file, ✕ a file failed or refused."""
    if not run.ok:
        return "[$error]✕[/]"
    if run.fallbacks or run.counts()[ResultStatus.PARTIAL]:
        return "[$warning]◐[/]"
    return "[$success]●[/]"


def _targets(run: RunRecord) -> str:
    shown = " ".join(run.targets[:3])
    return f"{shown} +{len(run.targets) - 3}" if len(run.targets) > 3 else shown


def _size(run: RunRecord) -> str:
    if run.kind is RunKind.RETRY:
        return f"retry · {count(run.translated, 'message')}"
    return count(len(run.files), "job")


def _coverage(report: ScanReport, entries: tuple[FallbackView, ...], lit: str | None) -> Card:
    """A row per target locale, a column per file: each cell's share of messages translated,
    and its fallbacks; the `lit` file's column lit."""
    files = [file.name for file in report.qualified]
    cells: list[Widget] = [Static("")]
    cells += [_head(name).set_class(name == lit, "-lit") for name in files]
    cells.append(_head("TOTAL", "total"))
    for target in report.targets:
        by_file = {cell.file: cell for cell in target.files}
        locale = f"[b $primary]{target.locale}[/] [$text-muted]{escape(target.name)}[/]"
        cells.append(Static(Content.from_markup(locale)))
        for name in files:
            cell = by_file.get(name)
            if cell is None:
                cells.append(HeatCell(0).set_class(name == lit, "-lit"))
                continue
            fallen = sum(_in(view, cell, report.output) for view in entries)
            share = percent(cell.reusable, cell.reusable + cell.to_translate)
            heat = HeatCell(share, f"◐ {fallen}" if fallen else "")
            cells.append(heat.set_class(name == lit, "-lit"))
        done = sum(cell.reusable for cell in target.files)
        messages = done + target.to_translate
        cells.append(Static(f"{done}/{messages}", classes="heat-total"))
    grid = Grid(*cells, id="heatmap")
    grid.styles.grid_size_columns = len(files) + 2
    grid.set_styles(f"grid-columns: 16 {' '.join('1fr' for _ in files)} 9;")
    scale = " ".join(f"[$heat-{step}]██[/]" for step in range(HEAT_STEPS))
    legend = Static(f"0% {scale} 100%   [$warning]◐ has fallbacks[/]", id="legend")
    layout = f"{report.source} → {count(len(report.targets), 'locale')} × "
    card = Card(grid, legend, title="Coverage", id="coverage")
    card.border_subtitle = escape(layout + count(len(files), "file"))
    return card


def _head(text: str, kind: str = "") -> Static:
    return Static(escape(text), classes=f"heat-head heat-{kind}" if kind else "heat-head")


def _in(view: FallbackView, cell: TargetFileView, output: Path) -> bool:
    """Whether the fallback is in the target file of `cell`: the record keeps its file relative
    to the tree's output, and its key in a bundle."""
    try:
        file = cell.path.resolve().relative_to(output.resolve()).as_posix()
    except ValueError:
        return False
    return view.entry.file.as_posix() == file and view.entry.key == cell.bundle_key
