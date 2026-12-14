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

Yahoo Finance supplies both the default price data and the default news headlines through yfinance; neither requires an API key in this application. News scoring uses a transparent keyword-based heuristic, so headlines are scored but the sentiment score is not a trained financial model. Yahoo Finance can rate-limit or return no headlines for some symbols; Alpaca and Finnhub remain optional alternatives.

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

The default watchlist is defined in `src/stock_intelligence/universe.py`. It contains 29 candidate companies across multiple sectors. It is a curated starting list, not a guarantee that every company remains in the conventional $2B-$10B mid-cap range; market capitalizations change and should be rechecked.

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

Auto-scan is enabled by default at 30-minute intervals and refreshes/rescans **only while the dashboard is open and active**. You can disable it or change the interval in the sidebar. Streamlit Community Cloud is not a persistent background scheduler. If the app sleeps, the scan will pause until it is active again.

All orders are simulated. No brokerage integration or real-money order execution is implemented. The current news scoring is a transparent keyword-based heuristic, not a trained financial model. Historical backtests are technical-only because current news feeds do not provide point-in-time historical news.

## Deployment

In Streamlit Community Cloud, set the app file path to:

`stock-intelligence/dashboard/app.py`

Dependencies are in `stock-intelligence/dashboard/requirements.txt`. No `.env` file or API key is required for the default Yahoo Finance price + Yahoo Finance news configuration.

The local SQLite database and report files are written under `stock-intelligence/data` and `stock-intelligence/reports` by default. Streamlit Community Cloud local storage may be ephemeral; use a persistent database or external storage before relying on long-term portfolio history.


## AP Research Q1 2027 options experiment

The research branch now includes a scheduled, paper-only options experiment. It uses Finnhub company news, Alpaca option-chain snapshots, a standardized technical/news scoring system, three independent portfolios, SQLite state persistence, scheduled GitHub Actions collection, and a Streamlit dashboard that refreshes the latest published research snapshot.

### Research documents
- [Complete AP Research assignment package](stock-intelligence/docs/AP_RESEARCH_ASSIGNMENT.md)
- [Full paper draft](stock-intelligence/docs/PAPER_DRAFT.md)
- [Detailed automated methodology](stock-intelligence/docs/AUTOMATED_RESEARCH_METHODOLOGY.md)
- [Options research protocol](stock-intelligence/docs/OPTIONS_RESEARCH_PROTOCOL.md)
- [Bibliography and source audit](stock-intelligence/docs/REFERENCE_AUDIT.md)
- [Observation schema](stock-intelligence/docs/RESEARCH_OBSERVATION_SCHEMA.md)
- [Automated research quickstart](stock-intelligence/docs/OPTIONS_RESEARCH_QUICKSTART.md)
- [API secrets and deployment setup](stock-intelligence/docs/SETUP_SECRETS.md)

### Automation setup
1. Rotate any credentials exposed in screenshots or messages.
2. Add `FINNHUB_API_KEY`, `ALPACA_API_KEY`, and `ALPACA_SECRET_KEY` as GitHub Actions secrets.
3. Set repository variable `ALPACA_OPTIONS_FEED` to `opra` if entitled, otherwise `indicative`.
4. Run the **Freeze Q1 research universe** workflow once before Q1.
5. Merge this PR into the default branch. GitHub scheduled workflows only run from the default branch; the collector checks out and writes to `research/options-experiment`.
6. Verify one manual scheduled collection before relying on unattended runs.

The collector attempts to run hourly on weekdays from 15:00 through 19:00 UTC, checks the NYSE calendar, and retains only the first successful run per session. It commits raw JSON observations, SQLite portfolio/equity history, CSV analysis, and `latest_research.json` to the research branch. The Streamlit dashboard reads the published snapshot, displays the three portfolio values and equity chart, and refreshes automatically. The browser does not need to remain open for collection.

**Important:** the workflow is not operational until the PR is merged, secrets and data-feed entitlements are configured, the universe is frozen, and a manual workflow run succeeds. The study is prospective; do not report Q1 2027 results before they exist. All trades are simulated and no brokerage order endpoint is called.
