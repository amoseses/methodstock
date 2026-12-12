"""Run three comparable strategies from supplied point-in-time observations."""
from datetime import datetime
from .options_simulator import OptionsPortfolio
from .research_logger import ResearchLogger\nfrom .config import settings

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
    Exit quotes must identify the exact held option contract. Holding duration
    is measured in elapsed calendar days here; callers should provide the
    correct session-date exit observations and validate market calendars.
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
            now = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            for name, portfolio in portfolios.items():
                decision = strategy_decision(row, name)
                combined = 0.60 * float(row["technical_score"]) + 0.40 * float(row["news_score"])
                logger.log_signal({"event_timestamp": stamp, "ticker": row["ticker"],
                    "strategy": name, "technical_score": row["technical_score"],
                    "news_score": row["news_score"], "combined_score": combined,
                    "decision": decision, "news_status": row.get("news_status"),
                    "articles": row.get("articles", []),
                    "technical_inputs": row.get("technical_inputs", {})})
                exits = {q["symbol"]: q for q in row.get("exit_quotes", [])}
                for symbol, position in list(portfolio.positions.items()):
                    quote = exits.get(symbol)
                    if quote:
                        opened = datetime.fromisoformat(position["opened_at"].replace("Z", "+00:00"))
                        session_index = row.get("session_index")\n                        opened_index = position.get("opened_session_index")\n                        if session_index is not None and opened_index is not None and int(session_index) - int(opened_index) >= holding_sessions:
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
