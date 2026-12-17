"""A run's pace, from the messages ended at each job's end, on a clock the test sets."""

import pytest

from i18n_ai.cli.tui.pace import Pace


def test_before_a_job_ends_there_is_no_estimate() -> None:
    pace = Pace(start=100)

    assert pace.left(50, now=110) is None
    assert pace.rate(110) == 0


def test_a_steady_run_estimates_from_its_rate() -> None:
    pace = Pace(start=0)
    pace.record(20, 10)
    pace.record(40, 20)

    assert pace.rate(40) == 30  # 20 messages in 40 s
    assert pace.left(50, now=40) == 60  # 30 more at 30 a minute


def test_a_stall_lowers_the_rate_as_the_time_goes() -> None:
    pace = Pace(start=0)
    pace.record(30, 30)

    assert pace.rate(30) == 60
    assert pace.rate(60) == 30


def test_the_rate_is_over_the_last_minute() -> None:
    pace = Pace(start=0)
    pace.record(30, 100)  # a fast start
    pace.record(90, 110)

    assert pace.rate(90) == pytest.approx(10)  # 10 messages since t=30, 60 s ago


def test_nothing_moving_gives_no_estimate() -> None:
    pace = Pace(start=0)
    pace.record(10, 0)

    assert pace.left(50, now=20) is None
