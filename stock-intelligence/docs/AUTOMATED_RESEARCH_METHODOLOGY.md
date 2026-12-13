# Automated Research Methodology: MethodStock Options Paper-Trading Experiment

**Research period:** January 4–March 31, 2027 (NYSE sessions in Q1 2027)  
**Study type:** Prospective, quantitative, comparative paper-trading simulation  
**Software:** MethodStock Python/Streamlit application, GitHub Actions, Finnhub company-news API, Alpaca options market-data API, SQLite, pandas, SciPy  
**Execution:** Paper simulation only; no brokerage order endpoint is used.

## 1. Research question and hypotheses

**Research question:** To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?

The primary comparison is the news-only portfolio versus the technical-only portfolio. The combined portfolio is a secondary exploratory strategy.

- H0: The mean paired daily return difference between the news-only and technical-only portfolios is zero.
- H1: The mean paired daily return difference between the news-only and technical-only portfolios is not zero.

The hypothesis is two-sided because the study does not assume in advance that either information source will outperform the other.

## 2. Study design and units

The design is a prospective, repeated-observation comparison of three independent simulated portfolios. The unit of observation is one ticker's eligible signal/option-quote record at a scheduled collection run. Portfolio returns are aggregated by NYSE trading session. The three strategies use the same frozen company list, collection timestamps, option contract eligibility rules, starting capital, position limits, holding-period rule, fees, and slippage assumptions.

No participants are recruited, no survey is administered, and no real-money trades are placed.

## 3. Universe and sample selection

The repository contains a predefined candidate list of 29 U.S.-listed companies. Before Q1 collection begins, the researcher runs `scripts/freeze_research_universe.py`. The script retrieves market capitalization and average daily share volume through the current Yahoo Finance company metadata interface and applies these criteria:

- Market capitalization between USD 2 billion and USD 10 billion, inclusive.
- Average daily share volume of at least 200,000 shares.
- Duplicate ticker symbols are removed.

The script saves eligible and rejected companies, the candidate list, the criteria, and the screening timestamp in `data/research/universe.json`. The eligible ticker list is frozen for the quarter. No companies are silently substituted after collection begins. A ticker may fail to produce an observation on a given day because of missing data, unavailable option contracts, or a provider error; the failure is recorded.

**Important limitation:** the market-cap and average-volume values are provider metadata captured at the time the universe is frozen, not a complete historical point-in-time membership series. The result is a fixed sample selected before the observation period, not a claim that each constituent remains in the mid-cap range every day.

## 4. Data sources and collection

### 4.1 Company news
Finnhub's `company-news` endpoint supplies ticker-specific headlines, summaries, publisher/source names, URLs, IDs, and publication timestamps. The API key is read from the `FINNHUB_API_KEY` environment variable or platform secret. It is never stored in source code or research output.

Finnhub is a news-data provider in this project, not the scoring model. The system does not use Finnhub's premium company-news sentiment endpoint. The news score is computed locally by the fixed lexicon described below. The study therefore measures a transparent headline/summary heuristic applied to Finnhub company news, not FinBERT, GPT, or a trained language model.

Only articles with a parseable, timezone-aware publication timestamp no later than the signal cutoff are accepted. Undated and future-dated items are excluded. Duplicate article IDs, URLs, or normalized headlines are removed.

### 4.2 Underlying stock prices
Daily OHLCV history is retrieved using the configured price provider (Yahoo Finance by default; Alpaca stock bars may be selected). The technical indicators use completed daily bars only. The current session's incomplete daily candle is removed before scoring.

### 4.3 Options quotes
The Alpaca option-chain snapshot endpoint supplies the latest option quote and Greeks. A separate Alpaca options-contract metadata endpoint supplies the contract's multiplier, deliverables, open interest, and open-interest date. The selected quote feed is configured with `ALPACA_OPTIONS_FEED` and recorded with each run. OPRA is preferred when the account has the necessary subscription and agreement. Alpaca's indicative feed may be delayed and modified; it is not interchangeable with OPRA.

New entries require contract metadata showing a 100 multiplier, 100-share size, and exactly one undelayed equity deliverable matching the underlying ticker. They also require open interest of at least 100 contracts and an open-interest date no later than the signal cutoff and no more than seven calendar days old. Existing positions can still be exited using exact-symbol quotes even if current open interest is unavailable. If contract metadata cannot be retrieved, the ticker produces no eligible entry.

### 4.4 Collection schedule and timestamps
A GitHub Actions workflow is scheduled hourly on weekdays from 15:00 through 19:00 UTC. The collector checks the NYSE calendar and exits when the exchange is closed. These attempts span 10:00 a.m.–2:00 p.m. Eastern Standard Time or 11:00 a.m.–3:00 p.m. Eastern Daylight Time. The first successful collection for a session is retained; the daily run key makes later attempts no-ops, providing resilience to a delayed or failed scheduled attempt.

The signal cutoff is set 20 minutes before the execution collection time. This accommodates the possibility that the selected indicative options feed is delayed by up to 15 minutes. Technical indicators use the latest completed daily bar available before the run. News articles must have been published by the cutoff. Option quote timestamps must be after the cutoff, no later than the execution time, and no older than the configured maximum quote age (default 900 seconds). All timestamps are timezone-aware and stored in ISO-8601 format.

The NYSE session index is generated from the exchange calendar beginning January 1, 2027. It increments once per scheduled NYSE session and is used to measure the holding period.

## 5. Standardized signal construction

All strategy inputs use the same numeric scale: -100 to +100. A positive score indicates a bullish direction, a negative score indicates a bearish direction, and a score near zero is neutral. These are heuristic scores, not probabilities, confidence levels, or expected returns. The score implementation is versioned as `standard-v1`.

### 5.1 Technical score

The technical score uses five fixed components calculated from completed daily OHLCV bars:

| Component | Rule | Points |
|---|---|---:|
| EMA trend | EMA(9) above EMA(21) | +25 |
| EMA trend | EMA(9) at/below EMA(21) | -25 |
| Price/VWAP proxy | Close above cumulative typical-price-volume VWAP proxy | +20 |
| Price/VWAP proxy | Close at/below the proxy | -20 |
| RSI | RSI 50–68 | +20 |
| RSI | RSI above 75 | -10 |
| RSI | RSI below 30 | +5 |
| RSI | RSI 30–below 45 | -15 |
| RSI | RSI 45–below 50 | -5 |
| RSI | RSI above 68 through 75 | +5 |
| Relative volume | Volume at least 1.3 times the 20-bar average and green candle | +15 |
| Relative volume | Volume at least 1.3 times the 20-bar average and red candle | -15 |
| Relative volume | Volume below 1.3 times average | 0 |
| Candle direction | Close above open | +10 |
| Candle direction | Close at/below open | -10 |

The raw component total has a theoretical range of -90 to +90. The normalized score is:

`TechnicalScore = 100 × (sum of component points / 90)`

The result is bounded to [-100, +100]. The VWAP measure in this implementation is a cumulative typical-price/volume proxy over the retrieved daily history; it is not true intraday session VWAP. This limitation is retained in the interpretation.

### 5.2 News sentiment score

The news module uses a fixed, documented phrase lexicon. Positive and negative phrase weights are added within each article's headline and summary. The article score is twice the raw phrase-weight sum, bounded to [-100, +100]. An article's recency weight has a fixed 72-hour half-life:

`w_i = 0.5 ^ (age_hours_i / 72)`

The ticker-level news score is the recency-weighted mean of accepted article scores:

`NewsScore = sum(w_i × ArticleScore_i) / sum(w_i)`

The result is bounded to [-100, +100]. If no timestamped article is available before the cutoff, `news_available=false`; the news-only and combined strategies take no new position for that ticker on that observation. Missing news is not treated as evidence of neutral sentiment.

### 5.3 Combined score and decision threshold

The combined score is:

`CombinedScore = 0.60 × TechnicalScore + 0.40 × NewsScore`

All scores are bounded to [-100, +100]. Each strategy uses the same directional thresholds:

- Score >= +25: buy one eligible long call.
- Score <= -25: buy one eligible long put.
- Score between -25 and +25: hold/no new position.

If the news feed is unavailable or no valid article is available, the news-only and combined strategies do not open a new position. The technical-only strategy remains eligible to act on its independently available technical score.

## 6. Option selection and simulated execution

For each signal ticker, the collector screens the option-chain snapshot for contracts meeting all of the following:

- 30 to 45 calendar days to expiration at entry.
- Absolute delta between 0.40 and 0.60.
- Relative bid/ask spread no greater than 20%, calculated as (ask - bid) / midpoint.
- Open interest of at least one, with a metadata date no later than the signal cutoff and no more than seven calendar days old.
- Verified standard contract multiplier and deliverables (100 shares of the same underlying).
- Positive ask, nonnegative bid, and ask not below bid.
- Quote timestamp within the configured freshness limit and after the signal cutoff.
- Standard OCC-style contract symbol that can be parsed into underlying, expiration, type, and strike.

The eligible contract closest to absolute delta 0.50 is selected; lower spread breaks ties. Only long calls and long puts are simulated. Short options, spreads, exercise, assignment, and adjusted deliverables are not modeled. Standard contracts use a 100-share multiplier.

Each of the three independent portfolios starts with USD 10,000. A new position is limited to 5% of current portfolio equity and at most 10 positions may be open. Only one option position per underlying may be open in each strategy portfolio. Entry is simulated at the ask plus 5 basis points of slippage. Exit is simulated at the bid minus 5 basis points of slippage. A fee of USD 0.65 per contract is charged on entry and exit. These are fixed simulation assumptions, not claims about actual execution.

Positions are closed when an exact-symbol bid quote is available after five NYSE sessions have elapsed. On the final NYSE session of Q1, the collector disables new entries and requests liquidation of all existing positions using the latest valid exact-symbol bid quote. If no valid quote is available, the position remains unresolved/open and is marked at its last valid bid after estimated exit slippage and the exit fee; it is not reported as a realized exit. The session index, not elapsed calendar days, determines the holding period. If a quote is missing, the position is not fabricated or silently closed; the last valid bid remains the mark and the position is reported as unresolved/open. Open positions at the quarter end must be identified separately from realized trades. Their final equity contribution is mark-to-market using the last valid bid and must be labeled unrealized.

## 7. Automated software workflow

1. The scheduled GitHub Actions job starts on a weekday at 15:00 UTC.
2. The collector checks the NYSE calendar and skips closed sessions.
3. It loads the frozen ticker universe from `data/research/universe.json`.
4. It captures the signal cutoff and retrieves completed stock bars and Finnhub company news.
5. It computes the standardized technical and news scores.
6. It retrieves Alpaca option-chain snapshots, filters entry contracts, and collects exact-symbol exit quotes for existing positions.
7. It creates a timestamped observation JSON file for that session.
8. The experiment runner updates three independent SQLite-backed paper portfolios, logs every signal and simulated fill, and persists each portfolio's cash and open positions.
9. It exports observations, trade/event CSVs, equity curves, daily metrics, paired tests, and a latest dashboard JSON snapshot.
10. GitHub Actions commits the research database and outputs to the research branch. The Streamlit dashboard polls the published JSON snapshot every minute by default; the browser does not need to remain open for data collection.

The SQLite database is committed to the research branch to preserve portfolio state between ephemeral GitHub Actions runners. The raw observation JSON files provide an auditable input record. Never place API credentials in the repository. The workflow must be merged into the repository's default branch before GitHub's scheduled trigger will execute; it explicitly checks out and writes results to `research/options-experiment`.

## 8. Dependent variables and statistical analysis

The primary dependent variable is cumulative net portfolio return relative to the USD 10,000 initial balance. The primary inferential comparison is the paired daily return difference between the news-only and technical-only portfolios.

Secondary outcomes include:
- Mean daily return.
- Standard deviation of daily returns.
- Percentage of positive-return days.
- Cumulative return.
- Maximum drawdown.
- Number of entries, exits, and unresolved positions.
- Combined-strategy performance.

The software aligns daily observations by session date and reports paired t-tests and Wilcoxon signed-rank tests for news versus technical, news versus combined, and technical versus combined. The final paper must report paired sample sizes, mean paired differences, test statistics, and p-values. A confidence interval and effect size should be added to the final analysis if calculated and validated. The quarter is short and the number of independent daily observations is limited; results may be underpowered. The final Q1 session is a liquidation-only collection run: no new positions are opened, and any available exact-symbol bid quotes are used to close existing positions. A nonsignificant result is not evidence that the strategies are equivalent.

## 9. Data integrity, audit trail, and exclusions

The raw observation files preserve signal and execution timestamps, ticker, scores, scoring version, news headlines and timestamps, technical inputs, quote symbols, bid/ask, delta, expiration, strike, feed, and quote timestamp. SQLite stores each strategy decision, article record, simulated trade, and portfolio state. Provider errors and tickers that fail to produce a valid observation are listed in the run output. Duplicate run keys are rejected to reduce duplicate execution.

No undated or future news article is accepted. No quote older than the maximum age is accepted. No missing quote is replaced with an underlying-stock price. No synthetic fixture may be included in empirical results. The final paper must retain the original raw observations, frozen universe, software commit, package versions, and any protocol deviations.

## 10. Ethics, limitations, and risk management

The study has no human participants and collects no participant personal information. Market/news provider terms and data licensing must be followed. API keys are held only in GitHub Actions secrets and Streamlit secrets. The software has no broker order submission module and cannot execute real trades. It is a paper simulator, not investment advice.

Limitations include a small one-quarter sample, a curated candidate universe, current metadata-based sample screening, possible provider outages, news-source coverage bias, heuristic sentiment classification, daily rather than intraday technical features, indicative-feed delays if OPRA is unavailable, quote staleness, incomplete open-interest data, imperfect simulated fills, and unrealized positions that may remain open when no valid exit quote is available. The system does not implement FinBERT, GPT, LSTM, or a learned trading model. Those methods appear in the literature but are not claims about this software.

## 11. Required pre-study setup

Before the first Q1 run:
1. Regenerate any API keys exposed in screenshots or messages.
2. Add `FINNHUB_API_KEY`, `ALPACA_API_KEY`, and `ALPACA_SECRET_KEY` as GitHub Actions secrets.
3. Configure `ALPACA_OPTIONS_FEED=opra` only if the account has OPRA access; otherwise select the available feed and record that limitation.
4. Run `python scripts/freeze_research_universe.py` once and inspect the eligible/rejected sample.
5. Confirm the generated `universe.json` is committed to the research branch.
6. Run the test suite and manually dispatch a test collection during an open market session after credentials are configured.
7. Confirm a complete observation JSON, SQLite update, CSV exports, and dashboard snapshot were committed.
8. Merge the workflow into the default branch to activate scheduled runs.
9. Archive this protocol and the software commit hash before Q1 data collection starts.

Do not describe the study as fully operational until these checks have succeeded.
