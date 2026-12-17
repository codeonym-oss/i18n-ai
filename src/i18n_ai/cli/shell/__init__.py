"""`i18n-ai shell`: every command at a prompt, run in-process, with completion from the command
tree. `prompt_toolkit` is imported here and nowhere else."""

from .completer import ShellCompleter
from .loop import Shell
from .words import split_words

__all__ = ["Shell", "ShellCompleter", "split_words"]
