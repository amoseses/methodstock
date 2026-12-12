from stock_intelligence.experiment import strategy_decision

def test_strategy_decisions_are_separate():
    row = {"news_score": 40, "technical_score": -40}
    assert strategy_decision(row, "news") == "CALL"
    assert strategy_decision(row, "technical") == "PUT"
    assert strategy_decision(row, "combined") == "HOLD"

def test_threshold_boundaries():
    assert strategy_decision({"news_score":25,"technical_score":0},"news") == "CALL"
    assert strategy_decision({"news_score":-25,"technical_score":0},"news") == "PUT"
