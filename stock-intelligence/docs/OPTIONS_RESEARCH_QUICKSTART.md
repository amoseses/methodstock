# Automated MethodStock research quickstart

## Important status
This is a scheduled **paper-trading** system, not a live brokerage trader. It collects one observation per ticker on each scheduled NYSE session. The scheduled GitHub Actions workflow must be merged into the repository's default branch before cron events will execute. It checks out and writes data to `research/options-experiment`.

## One-time setup before Q1 2027

1. Regenerate API credentials that have been exposed in screenshots or messages.
2. Add these GitHub repository Actions secrets:
   - `FINNHUB_API_KEY`
   - `ALPACA_API_KEY`
   - `ALPACA_SECRET_KEY`
3. Add repository variable `ALPACA_OPTIONS_FEED`:
   - `opra` if your Alpaca account has OPRA access and the required agreement.
   - `indicative` if that is the feed available to your account. Indicative quotes may be delayed/modified and are not equivalent to OPRA.
4. Install dependencies from `stock-intelligence`:
   
       pip install -r dashboard/requirements.txt -r requirements-research.txt

5. Freeze the sample once, before the study:
   
       python scripts/freeze_research_universe.py

   Inspect and commit `data/research/universe.json`. Do not regenerate it after the study starts.
6. Run tests:
   
       PYTHONPATH=src pytest -q tests

7. After secrets and the frozen sample are configured, manually dispatch the automated workflow during an open NYSE session. Confirm the workflow succeeds and commits:
   - `data/research/observations/YYYY-MM-DD.json`
   - `data/research/research.sqlite3`
   - `data/research/latest_research.json`
   - `data/research/equity_curve.csv`
   - `data/research/strategy_metrics.csv`
   - `data/research/paired_tests.csv`
   - `reports/research/research_events.csv`
   - `reports/research/option_trades.csv`
8. Merge the workflow into the repository default branch to enable scheduled execution. Confirm Actions are enabled and workflow permissions allow repository contents write.

## Scheduled operation

GitHub Actions runs weekdays at 15:00 UTC. The collector checks the NYSE calendar and skips closed sessions. The signal cutoff is 20 minutes before the collection time. The dashboard refreshes its remote research snapshot every minute by default; it does not need to stay open for collection.

The workflow writes only to the paper simulator. It does not use a broker trading API or submit real orders.

## Configuration

- `NEWS_PROVIDER=finnhub` is set in the workflow.
- `FINNHUB_API_KEY` is stored as an Actions secret.
- `ALPACA_API_KEY` and `ALPACA_SECRET_KEY` are Actions secrets.
- `ALPACA_OPTIONS_FEED` is a repository variable, defaulting to `opra`.
- Starting capital: $10,000 per strategy.
- Position cap: 5% of current equity per position.
- Maximum simultaneous positions: 10 per strategy.
- Entry slippage: 5 basis points; exit slippage: 5 basis points.
- Fee: $0.65 per contract on each side.
- Holding period: five NYSE sessions.
- Score range: -100 to +100; call threshold +25; put threshold -25.
- Combined score: 60% technical, 40% news.
- Option selection: 30–45 DTE, absolute delta 0.40–0.60, relative spread <=20%.

## How to interpret the score

The technical score is a fixed rule-based score from completed daily OHLCV bars. The news score is a recency-weighted lexicon score over timestamped Finnhub company-news headlines and summaries. Finnhub provides news data; the local MethodStock code computes the score. No FinBERT, GPT, or LSTM model is running in this version.

If no valid timestamped news is available, news-only and combined strategies do not open a new position for that ticker. The technical-only strategy can still trade.

## Data persistence and dashboard

Each scheduled run commits the SQLite database and JSON/CSV outputs to the research branch. This is how the portfolio state survives a fresh GitHub Actions runner. The Streamlit app reads `latest_research.json` from the branch and refreshes automatically. The raw JSON observations and database should be retained as the source of truth.

If the GitHub repository is private, the dashboard's raw-content URL must be replaced with an authenticated data source; the default raw URL is intended for a public repository.

## Limits

- The sample is frozen using current market metadata from Yahoo Finance before the quarter.
- The options quote endpoint is paired with Alpaca contract metadata; new entries require open interest >=100, a recent OI date, and a verified standard 100-share deliverable.
- OPRA data requires entitlement; indicative feed is delayed/modified.
- Missing exit quotes leave positions open and marked at the last valid bid.
- Q1 is a short period; significance tests may have low power.
- Do not treat paper fills as real execution or results as investment advice.
