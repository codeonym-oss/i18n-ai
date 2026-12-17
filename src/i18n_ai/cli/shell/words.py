"""The words of a line as the shell reads them, before it is finished."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Words:
    """`done` are the finished words, unquoted; `current` is the word under the cursor, as typed
    (an opening quote kept), empty after a space."""

    done: tuple[str, ...]
    current: str


def split_words(text: str) -> Words:
    """Split like a POSIX shell, but accept an unclosed quote: the line is still being typed."""
    words: list[str] = []
    word: list[str] = []
    raw: list[str] = []
    quote = ""
    started = False
    escaped = False
    for char in text:
        raw.append(char)
        if escaped:
            word.append(char)
            escaped = False
        elif char == "\\" and quote != "'":
            escaped = True
        elif quote:
            if char == quote:
                quote = ""
            else:
                word.append(char)
        elif char in "'\"":
            quote = char
            started = True
        elif char.isspace():
            if started or word:
                words.append("".join(word))
            word, raw, started = [], [], False
        else:
            word.append(char)
    if started or word or quote:
        return Words(tuple(words), "".join(raw))
    return Words(tuple(words), "")


def unquote(word: str) -> str:
    """The value of a word typed so far: `'locales/my dir` → `locales/my dir`."""
    for closing in ("", "'", '"'):
        found = split_words(f"{word}{closing} ")
        if found.done and not found.current:
            return found.done[-1]
    return word
