# Options research quickstart

## 1. Install

From the stock-intelligence directory:

    pip install -r dashboard/requirements.txt
    pip install -r requirements-research.txt

## 2. Configure options data

Set ALPACA_API_KEY and ALPACA_SECRET_KEY in the local environment or
Streamlit secrets. The Alpaca options adapter also requires provider-side
options-data entitlement. Credentials alone do not guarantee access to all
options feeds or historical endpoints.

## 3. Freeze the mid-cap sample

Use screen_midcap_universe() from research_universe.py with MarketData before
the observation period. The default screen is $2B-$10B market capitalization
and at least 200,000 average daily shares. Save the complete eligible and
rejected lists with the screening timestamp; do not silently replace companies
during Q1.

## 4. Capture observations

Use AlpacaOptionsData.snapshots() and eligible_contracts() for current option
snapshots. Collect timestamped news, technical inputs, scores, contract
quotes, and quote timestamps at the exact pre-registered observation times.
Assign a session_index that increments once per exchange trading session.
Record signal_timestamp separately from the next-session execution timestamp.

A live snapshot collector and unattended scheduler are not included in this
release. Do not use current snapshots to claim historical Q1 backtest results.

## 5. Run the experiment

Prepare a JSON array following RESEARCH_OBSERVATION_SCHEMA.md, then run:

    python scripts/run_options_experiment.py data/research/observations.json

The command writes strategy equity, descriptive metrics, paired tests,
drawdowns, event logs and trade logs beneath reports/research by default.

## 6. Dashboard

The Streamlit dashboard includes an AP Research options workbench. Upload the
same JSON observation array and run the three strategies. This is a paper
simulation only and does not connect to a brokerage.

## 7. Validate before formal data collection

- Confirm provider entitlements and data licensing.
- Verify timezone-aware timestamps and no information leakage.
- Use the same frozen company sample, dates, capital, contract filters and
  risk limits for all strategies.
- Confirm contract symbols and multiplier/deliverable details.
- Use actual exchange sessions for five-session exits.
- Back up SQLite and raw observations daily.
- Run the test suite and inspect every error before the formal study.
