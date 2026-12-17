"""Tab completion of an `i18n-ai` line, from the command tree itself: the commands, their
options and the choices of an option, so it never drifts from the CLI; and after an option or
an argument, i18n-ai's own values, by the parameter's name (see `values`)."""

import enum
import re
import shlex
from collections.abc import Iterable, Iterator
from typing import Any

from prompt_toolkit.completion import CompleteEvent, Completer, Completion
from prompt_toolkit.document import Document

from .values import Value, Values, paths
from .words import split_words, unquote

# Typer's Click objects carry no type hints of their own.
Command = Any
Param = Any

PROGRAM = "i18n-ai"
# The shell's own words, with what they do.
WORDS = {
    "help": "The commands, or one's help: help generate",
    "clear": "Clear the screen",
    "exit": "Leave the shell (or Ctrl+D)",
}
# Which values complete which parameter, by its name
LOCALES = {"targets", "source"}
PATHS = {"path", "output"}
# Typer adds these to the root; they mean nothing at a prompt.
_NOT_HERE = {"install_completion", "show_completion", "help", "version"}


def _params(command: Command) -> list[Param]:
    return [p for p in command.params if not p.hidden and p.name not in _NOT_HERE]


def _option(command: Command, name: str) -> Param | None:
    return next(
        (
            p
            for p in _params(command)
            if p.param_type_name == "option" and name in (*p.opts, *p.secondary_opts)
        ),
        None,
    )


def _takes_value(param: Param) -> bool:
    return not (param.is_flag or param.count)


def choices(param: Param) -> tuple[str, ...]:
    """The values an option allows, when its type is an enum."""
    descriptor = getattr(param, "type_descriptor", None)
    annotation = getattr(descriptor, "annotation", None)
    if isinstance(annotation, type) and issubclass(annotation, enum.Enum):
        return tuple(str(member.value) for member in annotation)
    return ()


def short_help(text: str | None) -> str:
    """The first line of a help text, without its Rich markup."""
    lines = (text or "").strip().splitlines()
    return re.sub(r"\[/?[a-z ]*\]", "", lines[0])[:70] if lines else ""


class ShellCompleter(Completer):
    """Completes the line before the cursor: a command, a sub-command, an option or a choice."""

    def __init__(self, root: Command, values: Values | None = None) -> None:
        self.root = root
        self.sources = values

    def get_completions(
        self, document: Document, complete_event: CompleteEvent
    ) -> Iterator[Completion]:
        words = split_words(document.text_before_cursor)
        done = list(words.done)
        if done[:1] == [PROGRAM]:
            done = done[1:]
        yield from self.complete(done, words.current)

    def complete(self, done: list[str], current: str) -> Iterator[Completion]:
        command, rest = self.walk(done)
        if hasattr(command, "commands"):
            if current.startswith("-"):
                yield from self._options(command, current)
                return
            for name, sub in sorted(command.commands.items()):
                if not sub.hidden and name.startswith(current):
                    yield Completion(name, -len(current), display_meta=short_help(sub.help))
            if command is self.root and not done:
                for name, meta in WORDS.items():
                    if name.startswith(current):
                        yield Completion(name, -len(current), display_meta=meta)
            return
        if rest:
            previous = _option(command, rest[-1])
            if previous is not None and _takes_value(previous):
                yield from self.values(previous, current)
                return
        if current.startswith("-"):
            yield from self._options(command, current)
            return
        argument = self.argument_at(command, rest)
        found = list(self.values(argument, current)) if argument is not None else []
        yield from found
        if not found and not current:
            yield from self._options(command, current)

    def walk(self, words: list[str]) -> tuple[Command, list[str]]:
        """Follow the command names in `words`: the command reached, and the words after it."""
        command = self.root
        index = 0
        while index < len(words) and hasattr(command, "commands"):
            word = words[index]
            if word.startswith("-"):
                option = _option(command, word)
                index += 2 if option is not None and _takes_value(option) else 1
                continue
            sub = command.commands.get(word)
            if sub is None:
                break
            command, index = sub, index + 1
        return command, words[index:]

    def argument_at(self, command: Command, rest: list[str]) -> Param | None:
        """The positional parameter the next word fills, if any is left."""
        filled = 0
        skip = False
        for word in rest:
            if skip:
                skip = False
            elif word.startswith("-"):
                option = _option(command, word)
                skip = option is not None and _takes_value(option)
            else:
                filled += 1
        for argument in (p for p in _params(command) if p.param_type_name == "argument"):
            if argument.nargs == -1 or filled == 0:
                return argument
            filled -= 1
        return None

    def values(self, param: Param, current: str) -> Iterable[Completion]:
        """The values of `param` that start with `current`."""
        for value in choices(param):
            if value.startswith(current):
                yield Completion(value, -len(current))
        name = param.name or ""
        typed = unquote(current)
        if name in PATHS:
            yield from _offer(paths(typed), current, typed)
        if self.sources is None:
            return
        if name in LOCALES:
            # `-t fr,de`: the locale after the last comma
            before, comma, last = typed.rpartition(",")
            yield from _offer(self.sources.locales(), current, last, before + comma)
        elif name == "preset":
            yield from _offer(self.sources.presets(), current, typed)
        elif name == "provider":
            yield from _offer(self.sources.providers(), current, typed)
        elif name == "model":
            provider, colon, model = typed.partition(":")
            if not colon:
                providers = (Value(f"{v.text}:", v.meta) for v in self.sources.providers())
                yield from _offer(tuple(providers), current, typed)
            else:
                yield from _offer(self.sources.models(provider), current, model, provider + colon)

    def _options(self, command: Command, current: str) -> Iterator[Completion]:
        for param in _params(command):
            if param.param_type_name != "option":
                continue
            if current in ("", "-", "--"):
                # One name per option: its long one
                names = [max(param.opts, key=len)]
            else:
                names = [n for n in (*param.opts, *param.secondary_opts) if n.startswith(current)]
            for name in names:
                yield Completion(name, -len(current), display_meta=short_help(param.help))


def _offer(
    values: Iterable[Value], current: str, typed: str, before: str = ""
) -> Iterator[Completion]:
    """The values starting with `typed`, each replacing the word under the cursor with `before`
    and the value, quoted when it holds a space."""
    for value in values:
        if value.text.lower().startswith(typed.lower()):
            text = before + value.text
            shown = shlex.quote(text) if re.search(r"[\s'\"]", text) else text
            yield Completion(shown, -len(current), display=value.text, display_meta=value.meta)
