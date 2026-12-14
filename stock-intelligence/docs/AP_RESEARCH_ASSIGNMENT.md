# AP Research assignment package

**Working title:** Comparing News-Sentiment and Technical-Signal Strategies in Simulated Options Trading  
**Study period:** Q1 2027  
**Status:** Prospective research protocol. Do not report results until data are collected and analyzed.

## Research question
To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?

## Introduction and rationale
Options are affected by the underlying stock price, time to expiration, implied volatility, and bid-ask spreads. Consequently, a directional signal does not necessarily translate into a profitable option trade. Prior research documents the importance of retail options execution costs (Bryzgalova et al., 2023; de Silva et al., 2026), variation in the predictive value of online investment research (Bradley et al., 2024), source-specific sentiment horizons (Li & Li, 2026), and information in historical price patterns (Murray et al., 2024). These studies motivate a controlled comparison but do not directly compare the specific signals and Q1 2027 sample in this project.

## Research gap
Existing work often examines options market structure, social-media sentiment, financial news, and technical forecasting separately. This project compares a fixed company-news sentiment score with a fixed technical score using the same frozen mid-cap candidate sample, option-contract filters, capital, and simulated execution rules. It is a narrow one-quarter case study, not a claim of universal strategy superiority.

## Methodology
The project uses a prospective quantitative simulation with three independent portfolios: news-only, technical-only, and combined (60% technical + 40% news). The candidate universe is frozen before Q1 using a $2B–$10B market-cap range and at least 200,000 average daily shares. The included freeze script saves eligible/rejected tickers, screening metadata, criteria, and timestamp.

Finnhub company-news articles are accepted only when their publication timestamps are timezone-aware and no later than the signal cutoff. A fixed phrase lexicon scores article headlines and summaries; scores are recency-weighted with a 72-hour half-life and normalized to -100 through +100. Technical scores use completed daily bars and five fixed components: EMA(9/21), price relative to a cumulative VWAP proxy, RSI categories, relative volume, and candle direction. The technical raw total is normalized to the same -100 to +100 range. Scores are heuristics, not probabilities or trained model predictions.

A score of +25 or higher signals a long call; -25 or lower signals a long put; intermediate scores signal hold. News-only and combined strategies do not open new positions when timestamped news is unavailable. Options are screened for 30–45 DTE, absolute delta 0.40–0.60, relative bid-ask spread no greater than 20%, open interest of at least 100 with a recent as-of date, and verified standard 100-share contract deliverables. The closest-to-0.50-delta eligible contract is selected. Entries are modeled at ask plus 5 bps slippage; exits at bid minus 5 bps. Fees are $0.65 per contract per side. Each portfolio begins with $10,000, risks at most 5% of equity per position, and holds at most 10 simultaneous positions. Positions are closed after five NYSE sessions when an exact-symbol exit quote is available.

GitHub Actions attempts collection hourly on weekdays from 15:00 through 19:00 UTC and checks the NYSE calendar. The first successful collection per session is retained; later attempts are idempotent no-ops. The signal cutoff is 20 minutes before the quote collection. Raw JSON observations, SQLite portfolio state, CSV outputs, and a latest dashboard snapshot are committed to the research branch. Streamlit polls the snapshot automatically. The workflow must be merged into the default branch before scheduled execution is active.

The primary outcome is net cumulative portfolio return; the primary statistical comparison is the paired daily return difference between news-only and technical-only portfolios. Secondary outcomes include mean daily return, daily standard deviation, positive-day frequency, cumulative return, maximum drawdown, trade counts, and combined strategy performance. Paired t-tests and Wilcoxon signed-rank tests are reported with paired sample sizes. The quarter is short, so statistical power may be limited.

## Logistics and feasibility

The repository includes standardized score modules, Finnhub news and Alpaca options adapters, a contract-metadata check, three paper portfolios, SQLite state/equity history, scheduled GitHub Actions collection, CSV/JSON exports, and an auto-refreshing Streamlit dashboard. Before Q1, the researcher must add API credentials as GitHub Actions secrets, confirm options-data entitlement, freeze and inspect the company universe, run the test suite, and complete one manual workflow run during an open NYSE session. The database, raw observations, and analysis outputs are committed to the research branch after collection, allowing portfolio state to survive a new workflow runner. Provider failures and missing ticker observations are retained rather than replaced with fabricated values. The system is feasible as a daily paper simulation, but depends on provider permissions, valid quotes, GitHub Actions availability, and the successful one-time setup.

## Ethics and risk management

No human participants or personal participant data are involved. Market and news data remain subject to provider terms and licensing. API credentials must be stored only in platform secrets; the credentials visible in the supplied screenshot must be regenerated before use. The simulator has no brokerage order-submission function and places no real-money trades. Missing exit quotes are not fabricated; unresolved positions remain open and are marked using the last valid bid less estimated exit costs. Synthetic test fixtures are excluded from empirical results. Raw observations, exclusions, scoring rules, software versions, and protocol deviations are retained to reduce selective reporting. The paper will disclose limitations including heuristic sentiment errors, data-feed delays, option metadata availability, simulated execution costs, small sample size, and the difference between company-news sentiment and social-media opinion.
## Results and conclusion
These sections must be completed only after Q1 data have been collected and audited. Report the frozen sample, observation and trade counts, missing data, portfolio returns, daily metrics, drawdowns, paired test results, open positions, and limitations. Do not fabricate results or present synthetic examples as findings.

## Full methodology and bibliography
- [Detailed automated research methodology](AUTOMATED_RESEARCH_METHODOLOGY.md)
- [Full paper draft](PAPER_DRAFT.md)
- [Bibliography and source audit](REFERENCE_AUDIT.md)
- [Operational quickstart](OPTIONS_RESEARCH_QUICKSTART.md)
- [Observation schema](RESEARCH_OBSERVATION_SCHEMA.md)
