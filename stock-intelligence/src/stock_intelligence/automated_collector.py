"""Daily, point-in-time collection and options paper-experiment runner.

Designed for a scheduled GitHub Actions job. It never connects to a brokerage.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import math
import re
import pandas as pd
import pandas_market_calendars as mcal

from .config import settings
from .providers import MarketData, NewsData
from .indicators import score_technical
from .news import score_news
from .options_provider import AlpacaOptionsData
from .research_logger import ResearchLogger
from .experiment import run_experiment
from .score_standard import combined_score, decision_from_score, SCORING_VERSION

NY = ZoneInfo("America/New_York")
RESEARCH_DIR = Path(__file__).resolve().parents[2] / "data" / "research"
UNIVERSE_PATH = RESEARCH_DIR / "universe.json"


def _calendar_session(now):
    calendar = mcal.get_calendar("NYSE")
    today = now.astimezone(NY).date()
    if today < datetime(2027, 1, 1).date() or today > datetime(2027, 3, 31).date():
        return None
    schedule = calendar.schedule(start_date="2027-01-01", end_date=today.isoformat())
    if schedule.empty:
        return None
    today_row = schedule.iloc[-1]
    market_open = today_row["market_open"].to_pydatetime()
    market_close = today_row["market_close"].to_pydatetime()
    if not market_open <= now <= market_close:
        return None
    quarter_schedule = calendar.schedule(start_date="2027-01-01", end_date="2027-03-31")
    final_session = quarter_schedule.index[-1].date()
    return {"session_index": len(schedule), "is_final_session": today == final_session}


def load_frozen_universe():
    if not UNIVERSE_PATH.exists():
        raise RuntimeError(
            "Frozen research universe is missing. Run scripts/freeze_research_universe.py "
            "before enabling scheduled collection."
        )
    data = json.loads(UNIVERSE_PATH.read_text())
    tickers = data.get("eligible_tickers", [])
    if not tickers:
        raise RuntimeError("Frozen universe contains no eligible tickers.")
    return tickers, data


def _parse_occ(symbol):
    match = re.fullmatch(r"([A-Z]{1,6})(\d{6})([CP])(\d{8})", symbol or "")
    if not match:
        return None
    expiry = datetime.strptime(match.group(2), "%y%m%d").date()
    return {"underlying": match.group(1), "expiration": expiry.isoformat(),
            "option_type": "call" if match.group(3) == "C" else "put",
            "strike": int(match.group(4)) / 1000}


def _valid_quote_time(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else None
    except (TypeError, ValueError, AttributeError):
        return None


def _collect_chain(options, ticker, signal_cutoff, existing_symbols):
    chain = options.snapshots(ticker)
    contract_rows = options.contracts(ticker, signal_cutoff, days_ahead=90)
    contract_by_symbol = {row.get("symbol"): row for row in contract_rows}
    execution_time = datetime.now(timezone.utc)
    entries, exits = [], []
    for snapshot in chain:
        symbol = snapshot.get("symbol")
        metadata = contract_by_symbol.get(symbol)
        if not metadata or metadata.get("underlying_symbol") != ticker:
            continue
        if metadata.get("status") != "active" or not metadata.get("tradable", False):
            continue
        if not options.is_standard_contract(metadata, ticker):
            continue
        quote = options._quote(snapshot)
        if not quote:
            continue
        quote_time = _valid_quote_time(quote.get("quote_timestamp"))
        if not quote_time or quote_time < signal_cutoff or quote_time > execution_time:
            continue
        age = (execution_time - quote_time).total_seconds()
        if age < 0 or age > settings.option_max_quote_age_seconds:
            continue

        expiry = datetime.fromisoformat(metadata["expiration_date"]).date()
        dte = (expiry - execution_time.date()).days
        kind = str(metadata.get("type", "")).lower()
        if kind not in ("call", "put"):
            continue
        oi = metadata.get("open_interest")
        oi_date = metadata.get("open_interest_date")
        oi_is_current_asof = False
        if oi is not None and oi_date:
            try:
                oi_day = datetime.fromisoformat(oi_date).date()
                oi_is_current_asof = (
                    oi_day <= signal_cutoff.date()
                    and (signal_cutoff.date() - oi_day).days <= 7
                )
            except ValueError:
                oi_is_current_asof = False

        enriched = {
            **quote,
            "underlying": ticker,
            "expiration": expiry.isoformat(),
            "dte": dte,
            "option_type": kind,
            "strike": float(metadata["strike_price"]),
            "spread_pct": ((quote["ask"] - quote["bid"]) / quote["mid"]) if quote["mid"] else 1.0,
            "provider": "Alpaca",
            "feed": settings.alpaca_options_feed,
            "quote_age_seconds": int(age),
            "open_interest": int(oi) if oi is not None else None,
            "open_interest_date": oi_date,
            "contract_multiplier": int(float(metadata["multiplier"])),
            "contract_size": int(float(metadata["size"])),
        }
        if symbol in existing_symbols:
            exits.append(enriched)
        delta = float(quote["delta"]) if quote.get("delta") is not None else float("nan")
        if (
            30 <= dte <= 45
            and math.isfinite(delta)
            and ((kind == "call" and delta > 0)
                 or (kind == "put" and delta < 0))
            and abs(abs(delta) - 0.50) <= 0.10
            and enriched["spread_pct"] <= 0.20
            and oi_is_current_asof
            and int(oi) >= settings.min_option_open_interest
        ):
            entries.append(enriched)
    entries.sort(key=lambda q: (abs(abs(float(q["delta"])) - 0.50), q["spread_pct"]))
    return entries, exits, execution_time

def collect_and_run():
    now = datetime.now(timezone.utc)
    session = _calendar_session(now)
    if session is None:
        today = now.astimezone(NY).date()
        status = "study_not_started" if today < datetime(2027, 1, 1).date() else "study_complete" if today > datetime(2027, 3, 31).date() else "market_closed"
        return {"status": status, "timestamp": now.isoformat()}
    session_index = session["session_index"]
    force_exit = session["is_final_session"]
    run_key = now.astimezone(NY).date().isoformat()
    RESEARCH_DIR.mkdir(parents=True, exist_ok=True)
    database = Path(settings.database_path)
    logger = ResearchLogger(database)
    try:
        if logger.run_completed(run_key):
            return {"status": "already_collected", "run_key": run_key}
        saved_positions = {}
        for name in ("news", "technical", "combined"):
            state = logger.load_portfolio(name)
            if state:
                saved_positions.update(state["positions"])
    finally:
        logger.close()

    tickers, universe = load_frozen_universe()
    # Signals are frozen at a cutoff 20 minutes before execution to accommodate
    # indicative option quotes that may be delayed by up to 15 minutes.
    collection_started = datetime.now(timezone.utc)
    signal_cutoff = collection_started - timedelta(minutes=20)
    market, news_provider = MarketData(), NewsData()
    options = AlpacaOptionsData()
    observations, errors = [], []
    for ticker in tickers:
        try:
            history = market.history(ticker, period="3mo", interval="1d")
            frame = history.copy()
            index = pd.to_datetime(frame.index)
            if index.tz is None:
                index = index.tz_localize(NY)
            else:
                index = index.tz_convert(NY)
            # Never score today's incomplete daily candle.
            frame.index = index
            frame = frame[frame.index.date < collection_started.astimezone(NY).date()]
            tech = score_technical(frame)
            raw_articles = news_provider.fetch(ticker, as_of=signal_cutoff)
            news = score_news(raw_articles, as_of=signal_cutoff)
            entries, exits, quote_collected_at = _collect_chain(
                options, ticker, signal_cutoff, set(saved_positions)
            )
            # Keep the actual cutoff and provider timestamps in every row.
            observations.append({
                "signal_timestamp": signal_cutoff.isoformat(),
                "timestamp": quote_collected_at.isoformat(),
                "session_index": session_index,
                "force_exit": force_exit,
                "ticker": ticker,
                "technical_score": tech["technical_score"],
                "news_score": news["news_score"],
                "news_available": news["news_available"],
                "news_status": news["news_status"],
                "scoring_version": SCORING_VERSION,
                "articles": news["articles"],
                "technical_inputs": {
                    "components": tech["technical_components"],
                    "rsi": tech["rsi"], "ema9": tech["ema9"],
                    "ema21": tech["ema21"], "vwap_proxy": tech["vwap"],
                    "volume_ratio": tech["volume_ratio"],
                    "latest_completed_bar": str(frame.index[-1]),
                },
                "option_quotes": entries,
                "exit_quotes": exits,
                "quote_feed": settings.alpaca_options_feed,
            })
        except Exception as exc:
            errors.append({"ticker": ticker, "error": str(exc)})

    if not observations:
        raise RuntimeError("No valid research observations collected: " + json.dumps(errors[:5]))
    execution_time = datetime.now(timezone.utc)
    observations_path = RESEARCH_DIR / "observations" / f"{run_key}.json"
    observations_path.parent.mkdir(parents=True, exist_ok=True)
    observations_path.write_text(json.dumps(observations, indent=2, default=str))

    portfolios, equity_rows = run_experiment(
        observations, str(database), starting_cash=settings.starting_cash,
        max_position_fraction=settings.max_position_fraction,
        max_open_positions=settings.max_open_positions,
        slippage_bps=settings.option_slippage_bps,
        fee_per_contract=settings.option_fee_per_contract,
        holding_sessions=5, run_key=run_key,
    )
    from .statistical_analysis import compare_strategies, maximum_drawdown
    equity_frame = pd.DataFrame(equity_rows)
    if not equity_frame.empty:
        # One final collection-time snapshot per strategy/session; per-ticker observations
        # are not treated as independent daily returns.
        equity_frame["session_date"] = pd.to_datetime(equity_frame["timestamp"], utc=True).dt.tz_convert(NY).dt.date.astype(str)
        equity_frame = equity_frame.sort_values("timestamp").drop_duplicates(
            ["session_date", "strategy"], keep="last")
    metric_input = equity_frame[["session_date", "strategy", "equity"]].rename(
        columns={"session_date": "timestamp"}
    ) if not equity_frame.empty else pd.DataFrame()
    metrics, comparisons = compare_strategies(
        metric_input
    ) if not metric_input.empty else (pd.DataFrame(), pd.DataFrame())
    equity_frame.to_csv(RESEARCH_DIR / "equity_curve.csv", index=False)
    metrics.to_csv(RESEARCH_DIR / "strategy_metrics.csv", index=False)
    comparisons.to_csv(RESEARCH_DIR / "paired_tests.csv", index=False)

    snapshots = []
    for name, portfolio in portfolios.items():
        snapshots.append({
            "name": name, "cash": portfolio.cash, "equity": portfolio.equity(),
            "return_pct": (portfolio.equity() / portfolio.starting_cash - 1) * 100,
            "open_positions": portfolio.positions,
            "max_drawdown_pct": maximum_drawdown(
                equity_frame[equity_frame.strategy == name].equity
            ) if not equity_frame.empty else 0.0,
        })
    latest = {
        "status": "completed", "run_key": run_key,
        "scanned_at": execution_time.isoformat(),
        "signal_cutoff": signal_cutoff.isoformat(),
        "session_index": session_index, "universe_count": len(tickers),
        "observations_count": len(observations), "errors": errors,
        "scoring_version": SCORING_VERSION,
        "news_provider": settings.news_provider,
        "options_provider": "Alpaca", "options_feed": settings.alpaca_options_feed,
        "paper_only": True, "portfolio_snapshots": snapshots,
        "latest_signals": [{
            "ticker": row["ticker"], "technical_score": row["technical_score"],
            "news_score": row["news_score"], "news_available": row["news_available"],
            "combined_score": (
                combined_score(row["technical_score"], row["news_score"],
                               settings.combined_tech_weight)
                if row["news_available"] else None
            ),
            "news_status": row["news_status"],
        } for row in observations],
        "metrics": metrics.to_dict(orient="records"),
        "paired_tests": comparisons.to_dict(orient="records"),
        "equity_history": equity_frame.to_dict(orient="records"),
    }
    (RESEARCH_DIR / "latest_research.json").write_text(json.dumps(latest, indent=2, default=str))
    return latest
