from stock_intelligence.simulator import Portfolio
from stock_intelligence.config import settings


def test_paper_portfolio_buys_only_on_buy_signal(monkeypatch):
    monkeypatch.setattr(settings, "starting_cash", 10_000.0)
    monkeypatch.setattr(settings, "max_position_fraction", 0.10)
    monkeypatch.setattr(settings, "max_open_positions", 10)
    monkeypatch.setattr(settings, "slippage_bps", 0.0)
    monkeypatch.setattr(settings, "fee_per_trade", 0.0)
    portfolio = Portfolio("combined")

    portfolio.mark_and_trade("CROX", 100.0, "HOLD")
    assert not portfolio.positions

    portfolio.mark_and_trade("CROX", 100.0, "BUY")
    assert "CROX" in portfolio.positions
    assert portfolio.positions["CROX"]["shares"] == 10.0
    assert portfolio.cash == 9_000.0


def test_paper_portfolio_sells_on_exit_signal(monkeypatch):
    monkeypatch.setattr(settings, "starting_cash", 10_000.0)
    monkeypatch.setattr(settings, "max_position_fraction", 0.10)
    monkeypatch.setattr(settings, "max_open_positions", 10)
    monkeypatch.setattr(settings, "slippage_bps", 0.0)
    monkeypatch.setattr(settings, "fee_per_trade", 0.0)
    monkeypatch.setattr(settings, "stop_loss_pct", 0.50)
    monkeypatch.setattr(settings, "take_profit_pct", 0.50)
    portfolio = Portfolio("combined")

    portfolio.mark_and_trade("CROX", 100.0, "BUY")
    portfolio.mark_and_trade("CROX", 110.0, "STRONG_EXIT")

    assert "CROX" not in portfolio.positions
    assert portfolio.cash == 10_100.0
