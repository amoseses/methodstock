# Secrets and one-time deployment setup

## Rotate exposed credentials first
The Finnhub API key and webhook secret shown in the development screenshot must be treated as compromised. Regenerate both in the Finnhub dashboard. The webhook URL is not used by this MethodStock implementation; the regenerated webhook secret should not be added to the repository unless a separately reviewed webhook feature is implemented.

Never put credentials in source files, JSON observations, screenshots, README files, or commits.

## Add GitHub Actions secrets
In the GitHub repository:
1. Open **Settings**.
2. Open **Secrets and variables** → **Actions**.
3. Select **New repository secret**.
4. Add the following exact names and their newly generated values:

| Secret name | Purpose |
|---|---|
| `FINNHUB_API_KEY` | Finnhub company-news API |
| `ALPACA_API_KEY` | Alpaca market-data authentication |
| `ALPACA_SECRET_KEY` | Alpaca market-data authentication |

Do not use an Alpaca brokerage trading key in any live-order feature; this project only uses market-data endpoints.

## Set the Alpaca options feed variable
Under **Settings → Secrets and variables → Actions → Variables**, create:

- Name: `ALPACA_OPTIONS_FEED`
- Value: `opra` if the account has the OPRA subscription and has completed the required agreement; otherwise use `indicative` if that is the available feed.

The indicative feed is delayed/modified and must be reported as a limitation. An OPRA value without entitlement will cause the data request to fail. Confirm the feed with a manual test run.

The contract metadata lookup uses the Alpaca paper Trading API base URL by default. If your credentials require a different API base, set the repository variable `ALPACA_TRADING_BASE_URL`; the current implementation only performs read-only contract metadata requests and never submits orders.

## Enable workflow write permissions
Under **Settings → Actions → General → Workflow permissions**, allow GitHub Actions to read and write repository contents. The collector must commit the research database and outputs to `research/options-experiment`. If repository policy prohibits write permissions, the scheduled commit step will fail and persistent state will not be retained.

## Freeze the sample before Q1
After the setup workflows are merged into the default branch:
1. Open **Actions**.
2. Select **Freeze Q1 research universe**.
3. Choose **Run workflow**.
4. Confirm that `stock-intelligence/data/research/universe.json` was committed to `research/options-experiment`.
5. Inspect the eligible and rejected tickers and archive the file.

This operation is intentionally one-time. The collector refuses to run if the frozen universe file is missing and does not re-screen companies during Q1.

## Activate scheduled collection
GitHub only executes scheduled workflows that are present on the repository's default branch. Merge the pull request into the default branch after reviewing the code. The workflow itself explicitly checks out and writes results to `research/options-experiment`.

The schedule is weekdays at 15:00 UTC. The collector checks the NYSE calendar and skips closed days and times. After merging, manually run **Automated options paper research** during an open NYSE session. Verify that the run succeeds and commits a daily JSON observation, SQLite database, CSV outputs, and `latest_research.json`.

## Streamlit dashboard
The Streamlit dashboard fetches `latest_research.json` from the public raw GitHub URL configured in `RESEARCH_DATA_URL` and refreshes the view every minute by default. It does not need Finnhub or Alpaca credentials because the scheduled workflow collects data. If the GitHub repository is private, the dashboard's data URL must be changed to an authenticated retrieval method; do not make a private research repository public just to enable this convenience.

## Recovery
- If a workflow fails, inspect its logs in **Actions** before rerunning.
- The SQLite database is the persistent source for open positions, cash, trades, and run status.
- Raw daily JSON files are retained as the immutable observation inputs.
- Do not delete or manually edit the database or observation files during the quarter.
- If a provider outage occurs, retain the error record and resume on the next session; do not backfill with current quotes or fabricated data.
