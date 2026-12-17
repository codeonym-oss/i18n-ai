"""The TUI's theme as the person last picked it, kept in i18n-ai's state directory
(`tui.json`); `I18N_AI_THEME` picks one for a session. Losing the choice costs nothing, so a
file that cannot be read or written is ignored, and the theme is dark."""

import json
import logging
import os
from pathlib import Path

from .answers import state_directory

logger = logging.getLogger(__name__)

NAMES = ("dark", "light")
DEFAULT = "dark"


def _file() -> Path:
    return state_directory() / "tui.json"


def load_theme() -> str:
    """`I18N_AI_THEME` when it names a theme, else the one picked last, else dark."""
    if (chosen := os.environ.get("I18N_AI_THEME")) in NAMES:
        return chosen
    try:
        saved = json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return DEFAULT
    theme = saved.get("theme") if isinstance(saved, dict) else None
    return theme if theme in NAMES else DEFAULT


def save_theme(name: str) -> None:
    try:
        _file().parent.mkdir(parents=True, exist_ok=True)
        _file().write_text(json.dumps({"theme": name}) + "\n", encoding="utf-8")
    except OSError as error:
        logger.warning("Could not remember the theme in %s: %s", _file(), error)
