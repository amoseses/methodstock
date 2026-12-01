# MethodStock — Stock Intelligence

A Streamlit research dashboard for a curated 30-company mid-cap candidate universe. It compares technical signals with company-news sentiment and maintains simulated paper portfolios.

## Dashboard

The Streamlit entry point is:

`stock-intelligence/dashboard/app.py`

The dashboard is designed as a split-screen market monitor:
- Signal monitor: technical score, news score, combined score, and model decision.
- News and catalysts: headlines, summaries, sources, publication times, and article sentiment.
- Paper portfolio: cash, equity, positions, and simulated buy/sell activity.
- Watchlist: a curated list of 30 mid-cap candidates.

## Local setup

From the repository root:

```bash
cd stock-intelligence
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

Yahoo Finance is the default price-data source and does not require an API key in this application. The default news provider is `none`, so technical scoring and the dashboard work without news credentials. News scores remain neutral/empty until a provider is configured.

## Optional news configuration

Set these values as environment variables locally or in Streamlit Community Cloud under **Manage app → Settings → Secrets**.

Finnhub:
```toml
NEWS_PROVIDER = "finnhub"
FINNHUB_API_KEY = "your_finnhub_key"
```

Alpaca:
```toml
NEWS_PROVIDER = "alpaca"
ALPACA_API_KEY = "your_alpaca_key"
ALPACA_SECRET_KEY = "your_alpaca_secret"
```

Never commit real API credentials to GitHub.

## Watchlist and strategy settings

The default watchlist is defined in `src/stock_intelligence/universe.py`. It contains 30 candidate companies across multiple sectors. It is a curated starting list, not a guarantee that every company remains in the conventional $2B-$10B mid-cap range; market capitalizations change and should be rechecked.

Optional settings:
- `PAPER_STARTING_CASH`: initial simulated cash (default 10000).
- `MAX_POSITION_FRACTION`: maximum position size as a fraction of current portfolio equity (default 0.10).
- `MAX_OPEN_POSITIONS`: maximum number of simultaneous positions (default 10).
- `COMBINED_TECH_WEIGHT`: technical share of combined score (default 0.60; news receives the remainder).
- `STOP_LOSS_PCT`: simulated stop-loss threshold (default 0.08).
- `TAKE_PROFIT_PCT`: simulated take-profit threshold (default 0.18).
- `UNIVERSE_MODE`: `all_candidates` scans the full list; `strict` applies the configured market-cap and average-volume filter.
- `UNIVERSE_TICKERS`: optional comma-separated override for the default 30 tickers.

## Paper trading behavior

The scanner analyzes the configured universe on each run. The combined portfolio only opens a position when the combined signal is BUY or STRONG_BUY. It sells a held position on SELL, STRONG_EXIT, stop-loss, or take-profit. Position size is capped and the portfolio may hold cash; it does not buy all 30 companies.

The dashboard's auto-scan option refreshes and rescans at the selected interval **only while the dashboard is open and active**. Streamlit Community Cloud is not a persistent background scheduler. If the app sleeps, the scan will pause until it is active again.

All orders are simulated. No brokerage integration or real-money order execution is implemented. The current news scoring is a transparent keyword-based heuristic, not a trained financial model. Historical backtests are technical-only because current news feeds do not provide point-in-time historical news.

## Deployment

In Streamlit Community Cloud, set the app file path to:

`stock-intelligence/dashboard/app.py`

Dependencies are in `stock-intelligence/dashboard/requirements.txt`. No `.env` file or API key is required for the default Yahoo Finance + technical-only configuration.

The local SQLite database and report files are written under `stock-intelligence/data` and `stock-intelligence/reports` by default. Streamlit Community Cloud local storage may be ephemeral; use a persistent database or external storage before relying on long-term portfolio history.
