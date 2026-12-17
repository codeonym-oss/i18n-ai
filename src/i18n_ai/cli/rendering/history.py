from datetime import timedelta

from rich.console import Console
from rich.table import Table

from ...application.exports.locale import ResultStatus, RunRecord


def render_runs(console: Console, runs: tuple[RunRecord, ...], project: str) -> None:
    if not runs:
        console.print(f"No runs yet in {project}.")
        return
    table = Table(title="Runs", title_justify="left", header_style="bold")
    table.add_column("When")
    table.add_column("Kind")
    table.add_column("Targets", style="cyan")
    table.add_column("Model")
    table.add_column("Files")
    table.add_column("Messages", justify="right")
    table.add_column("Fallbacks", justify="right")
    table.add_column("Took", justify="right")
    for run in runs:
        table.add_row(
            run.started.astimezone().strftime("%Y-%m-%d %H:%M"),
            run.kind.value,
            " ".join(run.targets),
            run.model,
            outcome(run),
            str(run.translated),
            f"[yellow]{run.fallbacks}[/]" if run.fallbacks else "0",
            took(run.duration),
        )
    console.print(table)


def outcome(run: RunRecord) -> str:
    """`3 written · 1 partial · 1 failed`, or `nothing to do`."""
    counts = run.counts()
    parts = [
        f"{counts[status]} {status.value}"
        for status in (
            ResultStatus.WRITTEN,
            ResultStatus.PARTIAL,
            ResultStatus.REFUSED,
            ResultStatus.FAILED,
        )
        if counts[status]
    ]
    return " · ".join(parts) or "nothing to do"


def took(duration: timedelta) -> str:
    """`42s`, `1m07s`, `2h05m`."""
    seconds = max(0, round(duration.total_seconds()))
    if seconds < 60:
        return f"{seconds}s"
    minutes, seconds = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m{seconds:02d}s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h{minutes:02d}m"
