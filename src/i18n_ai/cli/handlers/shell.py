import typer

from ...runtime.answers import state_directory
from .. import interactive
from ..common.runner import errors


def shell() -> None:
    """Run every command at a prompt, with completion and history: `generate`, not
    `i18n-ai generate`."""
    if not interactive.is_interactive(no_input=False):
        errors.print("[red]error:[/] the shell needs a terminal; run the commands themselves")
        raise typer.Exit(2)
    # Imported here: the app imports this handler; prompt_toolkit loads only for the shell
    from typer.main import get_command

    from ..app import app
    from ..shell import Shell

    Shell(get_command(app), history=state_directory() / "shell_history").run()
