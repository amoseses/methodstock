from datetime import datetime, timezone
from stock_intelligence.automated_collector import _calendar_session


def test_collector_is_inactive_before_q1_study_period():
    assert _calendar_session(datetime(2026, 12, 13, 15, 0, tzinfo=timezone.utc)) is None


def test_collector_is_inactive_after_q1_study_period():
    assert _calendar_session(datetime(2027, 4, 1, 15, 0, tzinfo=timezone.utc)) is None
