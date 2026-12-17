"""Every text colour of each theme against the surfaces it is drawn on keeps WCAG's 4.5:1."""

import pytest
from textual.theme import Theme

from i18n_ai.cli.tui.aurora import THEMES

SURFACES = ("background", "surface", "panel")
INKS = ("foreground", "text-muted", "primary", "secondary", "success", "warning", "error")
CHIPS = ("primary", "secondary", "accent", "warning", "error")  # pills of `background` text


def colour(theme: Theme, role: str) -> str:
    value = getattr(theme, role.replace("-", "_"), None) or theme.variables[role]
    assert isinstance(value, str)
    return value


def luminance(hex_colour: str) -> float:
    channels = [int(hex_colour.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(one: str, other: str) -> float:
    light, dark = sorted((luminance(one), luminance(other)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


# Each text colour, and the colour it is drawn on
PAIRS = [
    *((ink, surface) for ink in INKS for surface in SURFACES),
    *(("background", chip) for chip in CHIPS),
    ("warning", "warning-surface"),
    *((f"heat-{step}-text", f"heat-{step}") for step in range(5)),
]


@pytest.mark.parametrize("name", sorted(THEMES))
def test_every_text_keeps_its_contrast(name: str) -> None:
    theme = THEMES[name]
    poor = [
        f"{ink} on {surface}: {contrast(colour(theme, ink), colour(theme, surface)):.2f}"
        for ink, surface in PAIRS
        if contrast(colour(theme, ink), colour(theme, surface)) < 4.5
    ]
    assert poor == []
