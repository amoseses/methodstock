from .config import settings


def select_universe(tickers, market_data=None, count=None, seed=None):
    """Return a stable list of candidates; do not randomly omit watchlist names."""
    unique = list(dict.fromkeys(t.upper() for t in tickers if t))
    eligible = []
    rejected = []

    for ticker in unique:
        if settings.universe_mode != "strict":
            eligible.append(ticker)
            continue
        metadata = market_data.market_metadata(ticker) if market_data else {}
        cap = metadata.get("market_cap")
        volume = metadata.get("avg_volume")
        if cap is None or volume is None:
            rejected.append({"ticker": ticker, "reason": "missing market-cap/volume metadata"})
        elif settings.min_market_cap <= cap <= settings.max_market_cap and volume >= settings.min_avg_volume:
            eligible.append(ticker)
        else:
            rejected.append({"ticker": ticker, "reason": "outside configured mid-cap or volume screen"})

    if not eligible:
        raise RuntimeError("No eligible stocks. Check market data or set UNIVERSE_MODE=all_candidates.")

    limit = count if count is not None else settings.stocks_per_run
    chosen = eligible[:max(1, limit)]
    return chosen, {
        "candidate_count": len(unique),
        "eligible_count": len(eligible),
        "scanned_count": len(chosen),
        "rejected": rejected,
        "selection_method": "stable_order_no_random_sampling",
    }
