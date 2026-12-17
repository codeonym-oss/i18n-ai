from collections.abc import Sequence
from datetime import datetime, timedelta

BARS = "▁▂▃▄▅▆▇█"


def sparkline(values: Sequence[int]) -> str:
    """A bar per value, scaled to the largest: `▁▃█`; all low when every value is 0."""
    top = max(values, default=0)
    if top <= 0:
        return BARS[0] * len(values)
    return "".join(BARS[round(max(value, 0) * (len(BARS) - 1) / top)] for value in values)


def ago(when: datetime, now: datetime) -> str:
    """How long ago `when` was, for a glance: `now`, `5m ago`, `2h ago`, `yesterday`, `Mon`,
    `Oct 28`; days are counted in the local time."""
    since = now - when
    if since < timedelta(minutes=1):
        return "now"
    if since < timedelta(hours=1):
        return f"{int(since.total_seconds() // 60)}m ago"
    if since < timedelta(days=1):
        return f"{int(since.total_seconds() // 3600)}h ago"
    days = (now.astimezone().date() - when.astimezone().date()).days
    if days <= 1:
        return "yesterday"
    if days < 7:
        return when.astimezone().strftime("%a")
    local = when.astimezone()
    return f"{local:%b} {local.day}"  # not %-d, which Windows does not know
