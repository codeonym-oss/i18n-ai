from pathlib import Path
from typing import Annotated

import typer

from ...application.exports.locale import ListRunsQuery
from ...di import Bootstrap
from ..common import run
from ..rendering import render_runs


def history(
    limit: Annotated[int, typer.Option("--limit", "-n", min=1, help="How many runs to show.")] = 20,
) -> None:
    """List the runs made in this project, newest first: generations and retries, from the
    commands, the shell or the TUI."""

    async def flow(app: Bootstrap) -> int:
        runs = await app.mediator.send(ListRunsQuery())
        render_runs(app.console, runs[:limit], str(Path.cwd()))
        return 0

    run(flow)
