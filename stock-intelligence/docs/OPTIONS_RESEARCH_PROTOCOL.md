# Options research protocol

This document is the short operational protocol. The full methods specification is in [AUTOMATED_RESEARCH_METHODOLOGY.md](AUTOMATED_RESEARCH_METHODOLOGY.md), and the full manuscript is in [PAPER_DRAFT.md](PAPER_DRAFT.md).

## Research question
To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?

## Study arms
- News-only: timestamped Finnhub company-news headlines and summaries scored with the fixed local phrase lexicon.
- Technical-only: completed daily OHLCV bars scored with EMA(9/21), cumulative VWAP proxy, RSI, relative volume, and candle direction.
- Combined: 60% technical score + 40% news score.

All scores are bounded to -100 through +100. A score >= +25 buys an eligible long call; a score <= -25 buys an eligible long put; otherwise the strategy holds. If valid timestamped news is unavailable, news-only and combined strategies do not open a position.

## Sample
Freeze the candidate universe before Q1 with `python scripts/freeze_research_universe.py`. Criteria: market cap USD 2B–10B inclusive and average daily volume >=200,000. Save `data/research/universe.json`; do not re-screen or replace tickers during the quarter.

## Automated collection
GitHub Actions attempts collection hourly on weekdays from 15:00 through 19:00 UTC and checks the NYSE calendar. The first successful collection per session is retained; later attempts are idempotent no-ops. The signal cutoff is 20 minutes before the execution collection time. Technical scores use completed daily bars only. News articles must have timezone-aware publication times no later than the signal cutoff. Option quotes must be after the signal cutoff, before execution, and no older than 900 seconds.

## Options and paper execution
- 30–45 calendar DTE.
- Absolute delta 0.40–0.60; choose closest to 0.50, then lowest spread.
- Relative bid/ask spread <=20%.
- Entry at ask +5 bps slippage; exit at bid -5 bps.
- Fee: $0.65 per contract per side.
- Starting capital: $10,000 per strategy.
- Position sizing: up to 5% of current equity per position.
- Maximum 10 open positions per strategy; one position per underlying per strategy.
- Exit after five NYSE sessions using the exact held option symbol.
- Long calls and long puts only; standard 100-share multiplier assumed.

A separate Alpaca contract metadata request verifies a 100 multiplier, 100-share size, a single standard equity deliverable matching the underlying, and open interest >=100 with a recent date no later than the signal cutoff. OPRA requires account entitlement; indicative data may be delayed/modified. Missing exit quotes leave positions open and marked at the last valid bid less estimated exit slippage and fee.

## Analysis
Primary comparison: paired daily net returns for news-only versus technical-only. Secondary metrics: mean daily return, daily volatility, positive-day frequency, cumulative return, maximum drawdown, and combined-strategy outcomes. Report paired t-test and Wilcoxon results with paired sample sizes. The quarter may have low statistical power.

## Automation and persistence
The collector writes timestamped raw JSON observations, SQLite state, CSV exports, and `latest_research.json`. GitHub Actions commits these records to the research branch. The Streamlit dashboard polls the latest JSON snapshot and refreshes automatically. The scheduled workflow must be merged into the repository default branch before cron execution begins; it checks out and writes to `research/options-experiment`.

## Pre-study checks
1. Rotate exposed credentials and store new API keys as GitHub Actions secrets.
2. Configure Finnhub and Alpaca data credentials.
3. Select an Alpaca options feed for which the account is entitled.
4. Freeze and inspect the ticker universe.
5. Run tests and manually dispatch one open-session collection.
6. Verify raw JSON, SQLite, CSV exports, and Streamlit refresh.
7. Merge the workflow into the default branch and archive the final protocol/commit hash.

Paper simulation only. No broker order endpoint is called.
