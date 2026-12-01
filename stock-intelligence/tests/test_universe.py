from stock_intelligence.universe import COMPANIES, DEFAULT_TICKERS
from stock_intelligence.selection import select_universe


def test_default_universe_has_30_unique_companies():
    assert len(COMPANIES) == 30
    assert len(DEFAULT_TICKERS) == 30
    assert len(set(DEFAULT_TICKERS)) == 30


def test_default_selection_keeps_full_watchlist(monkeypatch):
    from stock_intelligence import selection

    monkeypatch.setattr(selection.settings, "universe_mode", "all_candidates")
    monkeypatch.setattr(selection.settings, "stocks_per_run", 30)
    chosen, metadata = select_universe(DEFAULT_TICKERS)
    assert chosen == DEFAULT_TICKERS
    assert metadata["scanned_count"] == 30
