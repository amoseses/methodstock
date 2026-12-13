from stock_intelligence.score_standard import combined_score, decision_from_score
from stock_intelligence.news import score_news
from stock_intelligence.indicators import score_technical
import pandas as pd


def test_common_score_scale_and_decision_thresholds():
    assert decision_from_score(25) == "CALL"
    assert decision_from_score(-25) == "PUT"
    assert decision_from_score(24.99) == "HOLD"
    assert combined_score(100, -100, 0.60) == 20


def test_news_rejects_missing_or_future_timestamps():
    result = score_news([
        {"headline": "Earnings beat", "published_at": ""},
        {"headline": "Earnings beat", "published_at": "2027-01-05T10:00:00Z"},
    ], as_of="2027-01-05T09:00:00Z")
    assert result["news_available"] is False
    assert result["news_score"] == 0


def test_news_score_is_bounded_and_timestamped():
    result = score_news([
        {"id": "1", "headline": "Company reports earnings beat and raises guidance",
         "published_at": "2027-01-05T08:00:00Z"}
    ], as_of="2027-01-05T09:00:00Z")
    assert result["news_available"] is True
    assert 0 <= result["news_score"] <= 100


def test_technical_score_uses_fixed_bounded_scale():
    dates = pd.date_range("2026-10-01", periods=40, freq="B")
    close = [100 + i * .5 for i in range(40)]
    frame = pd.DataFrame({
        "open": [x - .1 for x in close], "high": [x + .3 for x in close],
        "low": [x - .3 for x in close], "close": close,
        "volume": [100000] * 40
    }, index=dates)
    score = score_technical(frame)
    assert -100 <= score["technical_score"] <= 100
    assert score["scoring_version"] == "standard-v1"
