from textual.theme import Theme


def heat(scale: tuple[tuple[str, str], ...]) -> dict[str, str]:
    """A heat scale as the variables the styles read: `heat-N` and `heat-N-text`."""
    return {
        **{f"heat-{step}": background for step, (background, _) in enumerate(scale)},
        **{f"heat-{step}-text": text for step, (_, text) in enumerate(scale)},
    }


# The heat scale, empty to full: each step's background, then its text
HEAT_DARK = (
    ("#1A1826", "#8E89A6"),
    ("#163B33", "#BDEBDD"),
    ("#1F6B58", "#DDF8EF"),
    ("#33A487", "#04140F"),
    ("#54E1B8", "#06231C"),
)

AURORA = Theme(
    name="aurora",
    dark=True,
    foreground="#E9E7F2",
    background="#08070D",
    surface="#100F18",
    panel="#0C0B13",
    primary="#A99BFF",
    secondary="#71B7FF",
    accent="#54E1B8",
    success="#54E1B8",
    warning="#FFC46B",
    error="#FF7E93",
    variables={
        "border": "#26233A",
        "border-blurred": "#1D1A2A",
        "border-strong": "#34304A",
        "text-muted": "#8E89A6",
        "footer-background": "#0C0B13",
        "warning-surface": "#1A1508",
        "warning-border": "#4A3A16",
        **heat(HEAT_DARK),
    },
)
"""i18n-ai's dark theme: v2's ink, violet for the app, mint for what is done, amber for
fallbacks, coral for errors, sky for what runs."""

HEAT_LIGHT = (
    ("#ECEAF2", "#4F4B63"),
    ("#D2F1E6", "#0B4A3B"),
    ("#9FE3CE", "#06362B"),
    ("#3FB896", "#04140F"),
    ("#0B6E56", "#FFFFFF"),
)

AURORA_LIGHT = Theme(
    name="aurora-light",
    dark=False,
    foreground="#1B1A24",
    background="#FAF9FC",
    surface="#FFFFFF",
    panel="#F2F0F7",
    primary="#5B45D6",
    secondary="#1D62B0",
    accent="#0B6E56",
    success="#0B6E56",
    warning="#855600",
    error="#B92B45",
    variables={
        "border": "#DAD6E6",
        "border-blurred": "#E7E4EF",
        "border-strong": "#C6C0D8",
        "text-muted": "#5A566E",
        "footer-background": "#F2F0F7",
        "warning-surface": "#FFF4DC",
        "warning-border": "#E6C47A",
        **heat(HEAT_LIGHT),
    },
)
"""The same roles on paper: the violet, sky, mint, amber and coral darkened to keep their
contrast on a light ground, with a heat scale of its own."""

# The steps of either heat scale
HEAT_STEPS = len(HEAT_DARK)

# The themes by the name a person picks them by
THEMES = {"dark": AURORA, "light": AURORA_LIGHT}
