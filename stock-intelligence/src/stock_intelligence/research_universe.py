"""Freeze an eligible mid-cap sample using explicit point-in-time metadata."""
from datetime import datetime, timezone
from .config import settings

def screen_midcap_universe(tickers, market_data, min_market_cap=None,
                           max_market_cap=None, min_avg_volume=None):
    lower = settings.min_market_cap if min_market_cap is None else min_market_cap
    upper = settings.max_market_cap if max_market_cap is None else max_market_cap
    volume_floor = settings.min_avg_volume if min_avg_volume is None else min_avg_volume
    eligible, rejected = [], []
    seen = set()
    for raw in tickers:
        ticker = str(raw).strip().upper()
        if not ticker or ticker in seen:
            continue
        seen.add(ticker)
        metadata = market_data.market_metadata(ticker)
        cap, volume = metadata.get("market_cap"), metadata.get("avg_volume")
        if cap is None or volume is None:
            rejected.append({"ticker": ticker, "reason": "missing market-cap or average-volume metadata"})
        elif not lower <= float(cap) <= upper:
            rejected.append({"ticker": ticker, "reason": "market capitalization outside configured mid-cap range",
                             "market_cap": cap})
        elif int(volume) < volume_floor:
            rejected.append({"ticker": ticker, "reason": "average daily volume below minimum",
                             "avg_volume": volume})
        else:
            eligible.append({"ticker": ticker, "company": metadata.get("name", ticker),
                             "market_cap": float(cap), "avg_volume": int(volume)})
    return {
        "screened_at": datetime.now(timezone.utc).isoformat(),
        "criteria": {"min_market_cap": lower, "max_market_cap": upper,
                     "min_avg_volume": volume_floor},
        "eligible": eligible,
        "rejected": rejected,
        "selection_method": "predefined_universe_deterministic_eligibility_screen",
    }
