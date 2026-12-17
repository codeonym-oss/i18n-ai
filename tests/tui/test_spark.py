"""The sparkline and the time since a run, as Home shows them."""

import time
from datetime import UTC, datetime, timedelta

import pytest

from i18n_ai.cli.tui.kit.spark import ago, sparkline


def test_a_sparkline_scales_its_bars_to_the_largest_value() -> None:
    assert sparkline([0, 2, 8, 14]) == "▁▂▅█"


def test_a_sparkline_of_nothing_is_flat() -> None:
    assert sparkline([0, 0, 0]) == "▁▁▁"
    assert sparkline([]) == ""


NOW = datetime(2026, 12, 17, 15, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("since", "shown"),
    [
        (timedelta(seconds=30), "now"),
        (timedelta(minutes=5), "5m ago"),
        (timedelta(hours=2, minutes=59), "2h ago"),
    ],
)
def test_a_recent_time_is_counted(since: timedelta, shown: str) -> None:
    assert ago(NOW - since, NOW) == shown


def test_an_older_time_is_named() -> None:
    """Days are counted in the local time, UTC here."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("TZ", "UTC")
        time.tzset()
        try:
            assert ago(NOW - timedelta(days=1, hours=1), NOW) == "yesterday"
            assert ago(NOW - timedelta(days=3), NOW) == "Mon"
            assert ago(NOW - timedelta(days=50), NOW) == "Oct 28"
        finally:
            patch.undo()
            time.tzset()
