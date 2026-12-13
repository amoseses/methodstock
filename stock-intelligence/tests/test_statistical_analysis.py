import pandas as pd
from stock_intelligence.statistical_analysis import daily_strategy_returns, compare_strategies, maximum_drawdown

def test_returns_and_comparison():
    rows = [{"timestamp":"2027-01-04","strategy":s,"equity":1000}
            for s in ("news","technical","combined")]
    rows += [{"timestamp":"2027-01-05","strategy":s,"equity":1010 if s=="news" else 1005}
             for s in ("news","technical","combined")]
    frame = pd.DataFrame(rows)
    assert len(daily_strategy_returns(frame)) == 3
    metrics, tests = compare_strategies(frame)
    assert set(metrics.strategy) == {"news","technical","combined"}
    assert len(tests) == 3

def test_drawdown():
    assert maximum_drawdown([100,120,90,110]) == -25
