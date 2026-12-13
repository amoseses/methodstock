"""Restartable, point-in-time three-strategy options paper experiment."""
from datetime import datetime
from pathlib import Path
from datetime import timedelta
from zoneinfo import ZoneInfo
from .options_simulator import OptionsPortfolio
from .research_logger import ResearchLogger
from .config import settings
from .score_standard import combined_score, decision_from_score, SCORING_VERSION

STRATEGIES = ("news", "technical", "combined")

def strategy_decision(row, strategy):
    if strategy in ("news", "combined") and not row.get("news_available", True):
        return "HOLD"
    if strategy == "news":
        score = float(row["news_score"])
    elif strategy == "technical":
        score = float(row["technical_score"])
    elif strategy == "combined":
        score = combined_score(row["technical_score"], row["news_score"],
                               settings.combined_tech_weight)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    return decision_from_score(score)

def run_experiment(observations, database_path, starting_cash=10_000.0,
                   max_position_fraction=0.05, max_open_positions=10,
                   slippage_bps=5.0, fee_per_contract=0.65, holding_sessions=5,
                   run_key=None):
    """Apply timestamped observations and persist all three paper portfolios.

    A run_key (normally YYYY-MM-DD) makes scheduled daily collection idempotent.
    Positions survive process restarts through SQLite portfolio_state.
    """
    if holding_sessions < 1:
        raise ValueError("holding_sessions must be at least one.")
    portfolios = {name: OptionsPortfolio(name, starting_cash, max_position_fraction,
        max_open_positions, slippage_bps, fee_per_contract) for name in STRATEGIES}
    logger = ResearchLogger(database_path)
    equity_rows = []
    run_key = run_key or datetime.now().date().isoformat()
    started_at = datetime.now().astimezone().isoformat()
    if logger.run_completed(run_key):
        logger.close()
        raise ValueError(f"Research run {run_key} already completed; refusing duplicate execution.")
    try:
        logger.start_run(run_key, started_at)
        for name, portfolio in portfolios.items():
            saved = logger.load_portfolio(name)
            if saved:
                portfolio.cash = saved["cash"]
                portfolio.positions = saved["positions"]

        history = logger.load_equity_history()
        if history.empty and observations:
            first_execution = datetime.fromisoformat(
                sorted(observations, key=lambda x: x["timestamp"])[0]["timestamp"].replace("Z", "+00:00")
            )
            baseline_date = (first_execution.astimezone(ZoneInfo("America/New_York")).date()
                             - timedelta(days=1)).isoformat()
            for name, portfolio in portfolios.items():
                logger.log_equity({
                    "session_date": baseline_date,
                    "timestamp": baseline_date + "T23:59:59-05:00",
                    "session_index": 0, "strategy": name,
                    "cash": portfolio.starting_cash,
                    "equity": portfolio.starting_cash,
                    "open_positions": 0,
                })

        for row in sorted(observations, key=lambda x: x["timestamp"]):
            stamp = row["timestamp"]
            signal_stamp = row["signal_timestamp"]
            execution_time = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            signal_time = datetime.fromisoformat(signal_stamp.replace("Z", "+00:00"))
            if signal_time.tzinfo is None or execution_time.tzinfo is None:
                raise ValueError("Signal and execution timestamps must include UTC offsets.")
            if signal_time >= execution_time:
                raise ValueError("signal_timestamp must precede option execution timestamp.")
            for article in row.get("articles", []):
                published = article.get("published_at")
                if not published:
                    raise ValueError("Research articles require publication timestamps.")
                article_time = datetime.fromisoformat(published.replace("Z", "+00:00"))
                if article_time.tzinfo is None:
                    raise ValueError("News article publication timestamp must include a UTC offset.")
                if article_time > signal_time:
                    raise ValueError("News article publication occurs after signal_timestamp.")
            for quote in row.get("option_quotes", []) + row.get("exit_quotes", []):
                quote_stamp = quote.get("quote_timestamp")
                if not quote_stamp:
                    raise ValueError("Every option quote requires quote_timestamp.")
                quote_time = datetime.fromisoformat(quote_stamp.replace("Z", "+00:00"))
                if quote_time.tzinfo is None or quote_time < signal_time or quote_time > execution_time:
                    raise ValueError("Option quote must be timezone-aware and fall between signal and execution timestamps.")
            if "session_index" not in row:
                raise ValueError("Every observation requires session_index from the exchange calendar.")

            combined = (
                combined_score(row["technical_score"], row["news_score"],
                               settings.combined_tech_weight)
                if row.get("news_available", True) else None
            )
            for name, portfolio in portfolios.items():
                decision = strategy_decision(row, name)
                logger.log_signal({
                    "event_timestamp": signal_stamp, "ticker": row["ticker"],
                    "strategy": name, "technical_score": row["technical_score"],
                    "news_score": row["news_score"], "combined_score": combined,
                    "decision": decision, "news_status": row.get("news_status"),
                    "articles": row.get("articles", []),
                    "technical_inputs": row.get("technical_inputs", {}),
                    "software_version": SCORING_VERSION,
                })
                current_quotes = {q["symbol"]: q for q in row.get("option_quotes", [])}
                current_quotes.update({q["symbol"]: q for q in row.get("exit_quotes", [])})
                for symbol, position in list(portfolio.positions.items()):
                    quote = current_quotes.get(symbol)
                    if quote:
                        position["last_bid"] = float(quote["bid"])
                    opened_index = position.get("opened_session_index")
                    if quote and (row.get("force_exit", False) or (opened_index is not None and int(row["session_index"]) - int(opened_index) >= holding_sessions)):
                        trade = portfolio.close_long(symbol, quote["bid"], stamp, "five_session_exit")
                        if trade:
                            logger.log_trade(trade, position)
                desired = decision.lower()
                if desired in ("call", "put") and not row.get("force_exit", False):
                    candidates = [c for c in row.get("option_quotes", [])
                                  if c.get("option_type") == desired]
                    if candidates:
                        contract = candidates[0]
                        budget = portfolio.equity() * portfolio.max_position_fraction
                        unit_cost = float(contract["ask"]) * portfolio.contract_multiplier + portfolio.fee_per_contract
                        quantity = max(1, int(budget // unit_cost)) if unit_cost > 0 else 1
                        trade = portfolio.open_long(contract, quantity, stamp, row["session_index"])
                        if trade:
                            logger.log_trade(trade, contract)
                logger.save_portfolio(name, portfolio)
                equity_row = {
                    "session_date": execution_time.astimezone(ZoneInfo("America/New_York")).date().isoformat(),
                    "timestamp": stamp, "session_index": int(row["session_index"]),
                    "strategy": name, "cash": portfolio.cash,
                    "equity": portfolio.equity(),
                    "open_positions": len(portfolio.positions),
                }
                logger.log_equity(equity_row)
                equity_rows.append(equity_row)
        equity_rows = logger.load_equity_history().to_dict(orient="records")
        logger.export_csv(str(Path(settings.reports_dir) / "research"))
        logger.finish_run(run_key, "completed")
    except Exception as exc:
        logger.finish_run(run_key, "failed", str(exc))
        raise
    finally:
        logger.close()
    return portfolios, equity_rows
