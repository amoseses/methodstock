from stock_intelligence.options_simulator import OptionsPortfolio

def contract():
    return {"symbol": "TEST270115C00100000", "underlying": "TEST",
            "option_type": "call", "bid": 1.90, "ask": 2.00}

def test_long_option_uses_ask_and_exit_uses_bid():
    p = OptionsPortfolio("news", starting_cash=10_000, max_position_fraction=.05)
    opened = p.open_long(contract(), timestamp="2027-01-04T15:00:00+00:00")
    assert opened["fill_price"] == 2
    assert p.cash == 9_800
    closed = p.close_long(contract()["symbol"], 2.5, "2027-01-11T15:00:00+00:00")
    assert closed["net_pnl"] == 50
    assert p.cash == 10_050

def test_position_budget_blocks_expensive_contract():
    p = OptionsPortfolio("technical", starting_cash=1_000, max_position_fraction=.05)
    assert p.open_long(contract()) is None
    assert p.cash == 1_000


def test_open_position_equity_marks_net_exit_costs():
    p = OptionsPortfolio(
        "news", starting_cash=10_000, max_position_fraction=.05,
        slippage_bps=10, fee_per_contract=.65
    )
    p.open_long(contract(), timestamp="2027-01-04T15:00:00+00:00")
    expected = p.cash + (1.90 * (1 - .001) * 100) - .65
    assert abs(p.equity() - expected) < 1e-8
