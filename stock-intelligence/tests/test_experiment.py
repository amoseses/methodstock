from stock_intelligence.experiment import strategy_decision

def test_strategy_decisions_are_separate():
    row = {"news_score": 40, "technical_score": -40}
    assert strategy_decision(row, "news") == "CALL"
    assert strategy_decision(row, "technical") == "PUT"
    assert strategy_decision(row, "combined") == "HOLD"

def test_threshold_boundaries():
    assert strategy_decision({"news_score":25,"technical_score":0},"news") == "CALL"
    assert strategy_decision({"news_score":-25,"technical_score":0},"news") == "PUT"


def test_runner_logs_and_closes_on_session_index(tmp_path):
    from stock_intelligence.experiment import run_experiment
    symbol = "TEST270212C00100000"
    rows = [
        {
            "signal_timestamp": "2027-01-04T16:00:00-05:00",
            "timestamp": "2027-01-05T10:00:00-05:00",
            "session_index": 1,
            "ticker": "TEST",
            "technical_score": 0,
            "news_score": 40,
            "articles": [],
            "option_quotes": [{
                "symbol": symbol, "underlying": "TEST", "option_type": "call",
                "bid": 1.90, "ask": 2.00,
                "quote_timestamp": "2027-01-05T10:00:00-05:00"
            }],
        },
        {
            "signal_timestamp": "2027-01-11T16:00:00-05:00",
            "timestamp": "2027-01-12T10:00:00-05:00",
            "session_index": 6,
            "ticker": "TEST",
            "technical_score": 0,
            "news_score": 0,
            "articles": [],
            "option_quotes": [],
            "exit_quotes": [{
                "symbol": symbol, "bid": 2.50,
                "quote_timestamp": "2027-01-12T10:00:00-05:00"
            }],
        },
    ]
    portfolios, equity = run_experiment(rows, str(tmp_path / "research.sqlite3"))
    assert "TEST" not in portfolios["news"].positions
    assert any(t["side"] == "SELL_TO_CLOSE" for t in portfolios["news"].trades)
    assert equity


def test_runner_rejects_lookahead_news(tmp_path):
    import pytest
    from stock_intelligence.experiment import run_experiment
    rows = [{
        "signal_timestamp": "2027-01-04T16:00:00-05:00",
        "timestamp": "2027-01-05T10:00:00-05:00",
        "session_index": 1, "ticker": "TEST",
        "technical_score": 0, "news_score": 40,
        "articles": [{"headline": "future", "published_at": "2027-01-05T11:00:00-05:00"}],
        "option_quotes": [],
    }]
    with pytest.raises(ValueError, match="after signal_timestamp"):
        run_experiment(rows, str(tmp_path / "research.sqlite3"))


def test_portfolio_state_survives_scheduled_runs_and_duplicate_is_blocked(tmp_path):
    import pytest
    from stock_intelligence.experiment import run_experiment
    database = str(tmp_path / "persistent.sqlite3")
    symbol = "TEST270212C00100000"
    first = [{
        "signal_timestamp": "2027-01-04T09:40:00-05:00",
        "timestamp": "2027-01-04T10:00:00-05:00",
        "session_index": 1, "ticker": "TEST",
        "technical_score": 0, "news_score": 50,
        "option_quotes": [{
            "symbol": symbol, "underlying": "TEST", "option_type": "call",
            "bid": 1.90, "ask": 2.00,
            "quote_timestamp": "2027-01-04T09:59:00-05:00"
        }],
    }]
    first_portfolios, _ = run_experiment(first, database, run_key="2027-01-04")
    assert symbol in first_portfolios["news"].positions

    second = [{
        "signal_timestamp": "2027-01-05T09:40:00-05:00",
        "timestamp": "2027-01-05T10:00:00-05:00",
        "session_index": 2, "ticker": "TEST",
        "technical_score": 0, "news_score": 0,
        "option_quotes": [{
            "symbol": symbol, "underlying": "TEST", "option_type": "call",
            "bid": 2.00, "ask": 2.10,
            "quote_timestamp": "2027-01-05T09:59:00-05:00"
        }],
    }]
    second_portfolios, equity_history = run_experiment(second, database, run_key="2027-01-05")
    assert symbol in second_portfolios["news"].positions
    assert second_portfolios["news"].positions[symbol]["last_bid"] == 2.0
    # Three strategy baselines plus two daily observations for each strategy.
    assert len(equity_history) == 9

    with pytest.raises(ValueError, match="already completed"):
        run_experiment(second, database, run_key="2027-01-05")
