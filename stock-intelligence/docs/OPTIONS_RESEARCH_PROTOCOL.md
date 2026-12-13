# MethodStock Options Research Protocol

## Purpose and status
This protocol compares news-only, technical-only, and combined signals using long calls and long puts in three independent simulated portfolios. It is a prospective protocol, not a report of Q1 2027 findings. No brokerage orders are submitted.

## Research question
To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?

## Data validity and look-ahead controls
A current option snapshot is not a historical option quote. Current Yahoo Finance news is not a point-in-time historical news archive. Do not reconstruct Q1 2027 results using information published after the simulated decision time. Collect timestamped observations prospectively or obtain licensed historical options quotes and timestamped news archives. Historical option bars alone do not reproduce bid/ask execution assumptions.

Every observation requires signal_timestamp, execution timestamp, session_index, and quote_timestamp on every option quote. All timestamps must include a UTC offset. Article publication times must be no later than signal_timestamp. Quote timestamps must fall between signal_timestamp and execution timestamp. The experiment runner rejects news published after signal_timestamp and quote timestamps outside that interval.

## Sample and company eligibility
Freeze the sample before Q1 2027. Default screen: market capitalization $2B–$10B inclusive and average daily share volume at least 200,000. Save eligible and rejected companies, metadata, criteria, and screening timestamp. Do not silently replace companies during Q1.

## Strategy definitions
- News-only: use news_score.
- Technical-only: use technical_score.
- Combined: 0.60 × technical_score + 0.40 × news_score.
- Scores >= +25 produce a long-call signal; scores <= -25 produce a long-put signal; otherwise hold.
- Scores are expected on a -100 to +100 scale. Freeze scoring formulas and thresholds before data collection.
- The experiment runner accepts score values; it does not compute or validate source scoring formulas. The current application describes news score as a keyword-based heuristic, not a trained financial-language model. Document and freeze the technical-score formula before collection.

## Option contract filters
The Alpaca adapter targets 30–45 days to expiration, absolute delta within 0.10 of 0.50, maximum relative bid/ask spread of 20%, and known open interest meeting the configured minimum. Only standard long calls and long puts are modeled. Exclude adjusted contracts unless deliverables are explicitly modeled. Verify provider fields and entitlements against actual API responses before collection.

## Execution and holding period
Research runner defaults: $10,000 starting capital per strategy, maximum position size 5% of current portfolio equity, maximum 10 open positions, and one open position per underlying per strategy. Entries are simulated at ask and exits at bid, with configured slippage and per-contract fees. The simulator uses the standard 100-share contract multiplier; verify this and exclude adjusted contracts unless explicitly modeled.

Positions are eligible for exit after five exchange sessions have elapsed, using session_index and a quote for the exact held option symbol. The collector must increment session_index once per actual exchange trading session and supply exact-symbol exit quotes. If an exit quote is missing, do not discard the position; retain it and apply a pre-registered, consistent end-of-study valuation/liquidation rule.

## Outcomes and statistical analysis
Primary outcome: difference in net cumulative return between news-only and technical-only portfolios. Secondary outcomes: mean daily return, daily standard deviation, positive-day frequency, cumulative return, maximum drawdown, and combined strategy performance. Align strategies on common session dates. Report paired sample size, mean paired difference, paired t-test and Wilcoxon results where supportable, and confidence intervals/effect sizes when correctly calculated. A short quarterly sample may have low power; p > .05 is not proof of equivalence.

## Audit trail
Preserve raw observations, signal and execution timestamps, ticker, strategy, raw scores, decision, article headlines/source/URL/publication timestamps, technical inputs, option symbol, expiry, strike, type, delta, quote timestamp, bid, ask, fills, fees, net P/L, exclusion reason, software version, and protocol deviations. Back up raw observations and SQLite daily. Keep synthetic test fixtures separate from research observations.

## Known limitations and prerequisites
This release includes a snapshot/historical-bar adapter, paper simulator, observation-driven experiment runner, SQLite logger, statistical analysis, universe screen, dashboard upload workbench, and CLI. It does not include a fully unattended collector, guaranteed provider entitlement, historical point-in-time news replay, or verified persistent hosted storage. Streamlit Community Cloud local files may be ephemeral. Validate endpoint schemas, options entitlement, quote timestamps, open-interest availability, contract identifiers, licensing, durable storage, exchange calendar, and all tests before formal collection.
