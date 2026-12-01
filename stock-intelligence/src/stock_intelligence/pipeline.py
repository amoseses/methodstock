from datetime import datetime, timezone
from pathlib import Path
import json

import pandas as pd

from .config import settings, DEFAULT_TICKERS
from .universe import COMPANY_BY_TICKER
from .providers import MarketData, NewsData
from .selection import select_universe
from .indicators import score_technical
from .news import score_news
from .signals import generate_signals
from .storage import Store
from .simulator import Portfolio


def run_scan(tickers=None, seed=None):
    """Scan the complete configured watchlist and rebalance simulated portfolios."""
    market, news_provider = MarketData(), NewsData()
    tickers = tickers or DEFAULT_TICKERS
    chosen, selection_meta = select_universe(
        tickers, market, count=settings.stocks_per_run, seed=seed
    )
    store = Store(settings.database_path)
    scanned_at = datetime.now(timezone.utc)
    portfolios = [
        Portfolio("news"),
        Portfolio("technical"),
        Portfolio("combined"),
    ]
    for portfolio in portfolios:
        saved = store.load_portfolio_state(portfolio.name)
        if saved:
            portfolio.cash = saved["cash"]
            portfolio.positions = saved["positions"]

    output = []
    errors = []
    latest_prices = {}

    for ticker in chosen:
        try:
            hist = market.history(ticker, period="3mo", interval="1d")
            tech = score_technical(hist)
            try:
                articles = news_provider.fetch(ticker)
                news = score_news(articles, as_of=scanned_at)
            except Exception as exc:
                articles = []
                news = {
                    "news_score": 0.0,
                    "major_negative": False,
                    "article_count": 0,
                    "articles": [],
                    "news_status": f"unavailable: {exc}",
                }

            signals = generate_signals(
                tech["technical_score"],
                news["news_score"],
                news["major_negative"],
            )
            company = COMPANY_BY_TICKER.get(
                ticker, {"name": ticker, "sector": "Unclassified"}
            )
            row = {
                "scanned_at": scanned_at.isoformat(),
                "ticker": ticker,
                "company": company["name"],
                "sector": company["sector"],
                "price": tech["price"],
                "technical_score": tech["technical_score"],
                "news_score": news["news_score"],
                "combined_score": signals["combined"]["score"],
                "signals": signals,
                "articles": news["articles"],
                "news_status": news["news_status"],
                "technical_reasons": tech["reasons"],
                "rsi": tech["rsi"],
            }
            store.save_scan(row)
            latest_prices[ticker] = tech["price"]

            portfolios[0].mark_and_trade(
                ticker, tech["price"], signals["news"]["decision"], store
            )
            portfolios[1].mark_and_trade(
                ticker, tech["price"], signals["technical"]["decision"], store
            )
            portfolios[2].mark_and_trade(
                ticker, tech["price"], signals["combined"]["decision"], store
            )
            output.append(row)
        except Exception as exc:
            errors.append({"ticker": ticker, "error": str(exc)})

    snapshots = []
    for portfolio in portfolios:
        for ticker, position in portfolio.positions.items():
            latest_prices.setdefault(
                ticker, position.get("last_price", position["avg_cost"])
            )
        store.save_portfolio_state(portfolio.name, portfolio.cash, portfolio.positions)
        snapshots.append({
            "name": portfolio.name,
            "cash": portfolio.cash,
            "equity": portfolio.value(latest_prices),
            "open_positions": portfolio.positions,
        })

    result = {
        "scanned_at": scanned_at.isoformat(),
        "selected_tickers": chosen,
        "selection": selection_meta,
        "results": output,
        "errors": errors,
        "portfolio_snapshots": snapshots,
        "portfolio_mode": "paper_trading_only",
    }

    reports = Path(settings.reports_dir)
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "latest_scan.json").write_text(json.dumps(result, indent=2, default=str))
    if output:
        pd.DataFrame([
            {key: value for key, value in row.items()
             if key not in ("signals", "articles", "technical_reasons")}
            for row in output
        ]).to_csv(reports / f"signals_{scanned_at.date()}.csv", index=False)
    store.trades().to_csv(reports / "trades.csv", index=False)
    store.close()
    return result


def run_backtest(tickers=None, period="2y"):
    # Technical-only historical backtest. Current-news APIs do not provide
    # point-in-time historical news, so news/combined backtests are not implied.
    import yfinance as yf
    from .indicators import add_indicators

    tickers = tickers or DEFAULT_TICKERS
    rows = []
    for ticker in tickers:
        try:
            frame = yf.Ticker(ticker).history(
                period=period, interval="1d", auto_adjust=True
            )
            if len(frame) < 60:
                continue
            frame = frame.rename(columns={column: column.lower() for column in frame.columns})
            indicators = add_indicators(frame)
            cash, shares, entry = 10_000.0, 0.0, 0.0
            equity_curve = []
            for index in range(30, len(indicators) - 1):
                row = indicators.iloc[index]
                next_open = float(indicators.iloc[index + 1]["open"])
                score = 0
                score += 1 if row.ema9 > row.ema21 else -1
                score += 1 if row.close > row.vwap else -1
                score += 1 if pd.notna(row.rsi) and 50 < row.rsi < 68 else 0
                if shares == 0 and score >= 2:
                    shares = (cash * 0.10) / next_open
                    cash -= shares * next_open
                    entry = next_open
                elif shares > 0 and (
                    score <= -1 or next_open <= entry * 0.95 or next_open >= entry * 1.10
                ):
                    cash += shares * next_open
                    shares, entry = 0, 0
                equity_curve.append(cash + shares * float(row.close))
            final_value = cash + shares * float(indicators.iloc[-1].close)
            rows.append({
                "ticker": ticker,
                "final_value": final_value,
                "return_pct": (final_value / 10_000 - 1) * 100,
                "observations": len(equity_curve),
            })
        except Exception as exc:
            rows.append({"ticker": ticker, "error": str(exc)})

    output = pd.DataFrame(rows)
    reports = Path(settings.reports_dir)
    reports.mkdir(parents=True, exist_ok=True)
    output.to_csv(reports / "technical_backtest.csv", index=False)
    return output
