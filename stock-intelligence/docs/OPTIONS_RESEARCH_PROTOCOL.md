# MethodStock Options Research Protocol

## Purpose
This research-only extension compares news, technical, and combined signals using long calls and long puts. It never submits brokerage orders.

## Data-validity warning
A current option snapshot is not a historical option quote. Current Yahoo Finance news is not a point-in-time historical news archive. Do not reconstruct Q1 2027 results using information published after the simulated decision time. Capture timestamped observations prospectively or obtain licensed historical options quotes and timestamped news archives. Historical option bars do not by themselves reproduce bid/ask execution assumptions.

## Strategy definitions
- News: score threshold applied to the news sentiment score.
- Technical: score threshold applied to the technical score.
- Combined: 60% technical score plus 40% news score.
- Scores >= +25 produce long-call signals; scores <= -25 produce long-put signals; otherwise hold.
- Each strategy has an independent portfolio with identical starting capital and limits.

## Contract controls
The Alpaca snapshot adapter screens 30–45 days to expiration, absolute delta within 0.10 of 0.50, maximum relative bid/ask spread of 20%, and a known open-interest value meeting the configured minimum. Adjusted contracts should be excluded unless their deliverables are explicitly modeled.

## Execution and holding period
Entries are simulated at ask and exits at bid, plus configured slippage and fees. The experiment runner accepts point-in-time observations supplied by a collector. It requires exact-symbol exit quotes. The current runner measures the holding interval in elapsed calendar days, not exchange sessions; a production Q1 collector must use an exchange calendar and provide the five-session exit quote. Unclosed positions need a pre-registered mark/close rule.

## Audit trail
Preserve event timestamp, ticker, strategy, raw scores, decision, article publication timestamps and URLs, technical inputs, option symbol, expiry, strike, type, delta, quote timestamp, bid, ask, fills, fees, and net P/L. Back up SQLite and export CSVs.

## Statistical analysis
Calculate aligned daily portfolio returns, mean and standard deviation, positive-day frequency, cumulative return, and maximum drawdown. Paired tests require common observation dates. Report sample sizes, p-values, effect sizes and confidence intervals where supportable. A short quarterly sample may have low statistical power; p > .05 is not proof of equivalence.

## Known limitations
The Alpaca adapter requires eligible options-data access and valid credentials. This release does not provide a fully unattended scheduler, historical chain reconstruction, historical point-in-time news replay, or a guarantee of account entitlement. Validate endpoints, entitlements, timestamps, contract identifiers, data licensing, and persistence before formal collection.
