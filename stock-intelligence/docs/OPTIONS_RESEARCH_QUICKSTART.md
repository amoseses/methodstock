# Options research quickstart

## Status
This is an observation-driven paper simulation, not an unattended live collector and not a historical Q1 backtest. Q1 2027 is prospective as of December 12, 2026. Synthetic examples are for software testing only.

## 1. Install
From the stock-intelligence directory:

    pip install -r dashboard/requirements.txt
    pip install -r requirements-research.txt

## 2. Configure options data
Set ALPACA_API_KEY and ALPACA_SECRET_KEY in the local environment or Streamlit secrets. The adapter also requires provider-side options-data entitlement. Credentials alone do not guarantee access to all feeds or fields.

## 3. Freeze the mid-cap sample
Use screen_midcap_universe() from research_universe.py with MarketData before the observation period. The default screen is $2B-$10B market capitalization and at least 200,000 average daily shares. Save eligible and rejected records, metadata, criteria, and screening timestamp. Do not silently replace companies during Q1.

## 4. Freeze score formulas
Before the first observation, document the precise formula and normalization for technical_score and news_score. The experiment runner consumes these scores; it does not calculate the source scores. The current application describes its news score as a keyword heuristic, not a trained financial model. Preserve raw headlines, publication timestamps, technical inputs, score values, and software version. Do not tune thresholds after observing results.

## 5. Capture observations
Use AlpacaOptionsData.snapshots() and eligible_contracts() for current option snapshots after validating actual provider payloads and entitlements. Collect timestamped news, technical inputs, scores, contract quotes, and quote timestamps at pre-registered times. Record signal_timestamp separately from the next-session execution timestamp. Increment session_index once per actual exchange trading session.

A live scheduled collector and persistent remote storage are not included in this release. Do not use current snapshots to claim historical Q1 backtest results.

## 6. Run the experiment
Prepare a JSON array following RESEARCH_OBSERVATION_SCHEMA.md, then run:

    python scripts/run_options_experiment.py data/research/observations.json

The command writes strategy equity, descriptive metrics, paired tests, drawdowns, event logs, and trade logs beneath reports/research by default.

## 7. Dashboard
The Streamlit dashboard includes an AP Research options workbench. Upload the same JSON observation array and run the three strategies. This is paper simulation only and does not connect to a brokerage.

## 8. Validate before formal collection
- Confirm provider entitlements, API schema, and data licensing.
- Verify timezone-aware timestamps and no information leakage.
- Freeze the company sample, dates, capital, scoring rules, contract filters, and risk limits.
- Confirm standard contract multiplier and adjusted-contract handling.
- Use actual exchange sessions for five-session exits.
- Define an end-of-study rule for positions without exit quotes.
- Back up raw observations and SQLite daily to durable storage.
- Run the test suite and inspect every error before formal collection.
