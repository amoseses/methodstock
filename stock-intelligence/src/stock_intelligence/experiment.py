"""Run three comparable strategies from supplied point-in-time observations."""
from datetime import datetime
from .options_simulator import OptionsPortfolio
from .research_logger import ResearchLogger
from .config import settings

STRATEGIES = ("news", "technical", "combined")

def strategy_decision(row, strategy):
    if strategy == "news":
        score = float(row["news_score"])
    elif strategy == "technical":
        score = float(row["technical_score"])
    elif strategy == "combined":
        score = 0.60 * float(row["technical_score"]) + 0.40 * float(row["news_score"])
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    return "CALL" if score >= 25 else "PUT" if score <= -25 else "HOLD"

def run_experiment(observations, database_path, starting_cash=10_000.0,
                   max_position_fraction=0.05, max_open_positions=10,
                   slippage_bps=0.0, fee_per_contract=0.0, holding_sessions=5):
    """Execute supplied quote observations; no current-data historical replay.

    Each row requires timestamp, ticker, technical_score, news_score,
    option_quotes, and optionally exit_quotes, articles and news_status.
    Exit quotes must identify the exact held option contract. A session_index
    integer must increment once per exchange trading session; positions close
    after holding_sessions have elapsed on that index.
    """
    if holding_sessions < 1:
        raise ValueError("holding_sessions must be at least one.")
    portfolios = {name: OptionsPortfolio(name, starting_cash, max_position_fraction,
        max_open_positions, slippage_bps, fee_per_contract) for name in STRATEGIES}
    logger = ResearchLogger(database_path)
    equity_rows = []
    try:
        for row in sorted(observations, key=lambda x: x["timestamp"]):
            stamp = row["timestamp"]
            signal_stamp = row["signal_timestamp"]
            execution_time = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            signal_time = datetime.fromisoformat(signal_stamp.replace("Z", "+00:00"))
            if signal_time >= execution_time:
                raise ValueError("signal_timestamp must precede the option execution timestamp.")
            for article in row.get("articles", []):
                published = article.get("published_at")
                if published and datetime.fromisoformat(published.replace("Z", "+00:00")) > signal_time:
                    raise ValueError("News article publication occurs after signal_timestamp.")
            for quote in row.get("option_quotes", []) + row.get("exit_quotes", []):
                quote_stamp = quote.get("quote_timestamp")
                if not quote_stamp:
                    raise ValueError("Every option quote requires quote_timestamp.")
                quote_time = datetime.fromisoformat(quote_stamp.replace("Z", "+00:00"))
                if quote_time < signal_time or quote_time > execution_time:
                    raise ValueError("Option quote timestamp must fall between signal and execution timestamps.")
            if "session_index" not in row:
                raise ValueError("Every observation requires session_index (one integer per exchange session).")
            for name, portfolio in portfolios.items():
                decision = strategy_decision(row, name)
                combined = 0.60 * float(row["technical_score"]) + 0.40 * float(row["news_score"])
                logger.log_signal({"event_timestamp": signal_stamp, "ticker": row["ticker"],
                    "strategy": name, "technical_score": row["technical_score"],
                    "news_score": row["news_score"], "combined_score": combined,
                    "decision": decision, "news_status": row.get("news_status"),
                    "articles": row.get("articles", []),
                    "technical_inputs": row.get("technical_inputs", {})})
                current_quotes = {q["symbol"]: q for q in row.get("option_quotes", [])}
                current_quotes.update({q["symbol"]: q for q in row.get("exit_quotes", [])})
                for symbol, position in list(portfolio.positions.items()):
                    quote = current_quotes.get(symbol)
                    if quote:
                        position["last_bid"] = float(quote["bid"])
                    opened_index = position.get("opened_session_index")
                    if quote and int(row["session_index"]) - int(opened_index) >= holding_sessions:
                        trade = portfolio.close_long(symbol, quote["bid"], stamp, "holding_period_exit")
                        logger.log_trade(trade, position)
                desired = decision.lower()
                if desired in ("call", "put"):
                    for contract in row.get("option_quotes", []):
                        if contract.get("option_type") == desired:
                            trade = portfolio.open_long(contract, 1, stamp, row.get("session_index"))
                            if trade:
                                logger.log_trade(trade, contract)
                                break
                equity_rows.append({"timestamp": stamp, "strategy": name,
                    "cash": portfolio.cash, "equity": portfolio.equity(),
                    "open_positions": len(portfolio.positions)})
        logger.export_csv(str(__import__("pathlib").Path(settings.reports_dir) / "research"))
    finally:
        logger.close()
    return portfolios, equity_rows
