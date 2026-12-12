# Options research quickstart

## 1. Install

From the stock-intelligence directory:

    pip install -r dashboard/requirements.txt
    pip install -r requirements-research.txt

## 2. Configure options data

Set ALPACA_API_KEY and ALPACA_SECRET_KEY in the local environment or the
Streamlit secrets configuration. The Alpaca options adapter also requires
provider-side options-data entitlement. Credentials alone do not guarantee
access to OPRA data or historical endpoints.

## 3. Capture observations

Use AlpacaOptionsData.snapshots() to obtain current option snapshots and
eligible_contracts() to apply expiry, delta, spread and open-interest filters.
Collect and persist timestamped news, technical inputs, scores, contract
quotes, and quote timestamps at the exact pre-registered observation times.
Assign a session_index that increments once per exchange trading session.

A live snapshot collector and unattended scheduler are not included in this
release. Do not use current snapshots to claim historical Q1 backtest results.

## 4. Run the experiment

Prepare a JSON array following RESEARCH_OBSERVATION_SCHEMA.md, then run:

    python scripts/run_options_experiment.py data/research/observations.json

The command writes strategy equity, descriptive metrics, paired tests,
drawdowns, event logs and trade logs beneath reports/research by default.

## 5. Dashboard

The Streamlit dashboard includes an AP Research options workbench. Upload the
same JSON observation array and run the three strategies. This is a paper
simulation only and does not connect to a brokerage.

## 6. Validate before formal data collection

- Confirm options-data provider entitlements and licensing.
- Verify timestamps are timezone-aware and do not include future information.
- Use the same universe, timestamps, capital, contract filters and risk limits
  for all three strategies.
- Confirm contract symbols and multiplier/deliverable details.
- Use actual exchange sessions for five-session exits.
- Back up SQLite and raw observations daily.
- Run the test suite and inspect every error before the formal study.
