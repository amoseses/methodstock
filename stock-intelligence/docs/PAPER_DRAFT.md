# Comparing News-Sentiment and Technical-Signal Strategies in Simulated Options Trading

**A prospective quantitative study of eligible U.S. mid-cap companies during Q1 2027**

**Manuscript status:** Protocol and methods draft. The empirical study has not yet been conducted; no results are claimed.

## Abstract

This study proposes a prospective quantitative comparison of news-sentiment and technical-signal strategies for long options on a predefined sample of eligible U.S. mid-cap companies during the first quarter of 2027. Three independent paper portfolios will be evaluated: a news-only strategy, a technical-only strategy, and a combined strategy that weights the technical score at 60% and the news score at 40%. Both scores are standardized to a common bounded scale from -100 to +100 and use the same directional thresholds. News headlines and summaries are obtained from Finnhub and scored using a fixed, timestamp-aware phrase lexicon. Technical scores are calculated from completed daily price and volume bars using exponential moving averages, a cumulative VWAP proxy, relative strength index, relative volume, and candle direction. Eligible options are selected using a fixed maturity, delta, and spread screen. Simulated entries occur at the ask and exits at the bid, with explicit slippage and per-contract fees. A scheduled GitHub Actions process collects data, updates SQLite-backed portfolios, and publishes records for a Streamlit dashboard. The primary outcome is the difference in daily and cumulative net simulated returns between news-only and technical-only portfolios. The protocol includes point-in-time timestamp checks and an auditable record of observations and software versions. The system is designed for paper simulation only and does not submit brokerage orders. Because Q1 2027 is a future study period at the protocol stage, no empirical findings or conclusions are reported.

**Keywords:** options trading, financial news, sentiment analysis, technical indicators, retail trading, paper trading, mid-cap equities, transaction costs

## Introduction

Financial market decisions can be informed by company announcements, investment commentary, or patterns in historical prices. These sources are often discussed as distinct forms of information, but they may influence the same trading decision. Comparing them is difficult when the outcome is an options contract rather than the underlying stock. An option's value is affected by the underlying share price, time to expiration, implied volatility, and the bid-ask spread. A strategy may correctly predict the direction of a stock and still lose money on an option after volatility changes, time decay, spreads, and transaction costs.

The growth of retail options trading makes these execution effects important. Bryzgalova, Pavlova, and Sikorskaya (2023) study retail options activity and market structure using transaction-level data. Their work documents the importance of wholesaler routing and the characteristics of retail option execution. De Silva, So, and Smith (2026) find that retail investors often purchase options before earnings announcements when expected volatility is elevated, and report that overpayment, bid-ask spreads, and delayed exits contribute to losses in their sample. These studies demonstrate why a comparison should measure net option portfolio outcomes rather than directional prediction alone.

The informativeness of investor opinion may also vary by source and period. Bradley et al. (2024) examine investment research posted on Reddit's WallStreetBets and report that the predictive value of due-diligence recommendations changed around the GameStop event. Li and Li (2026) similarly show that different sentiment sources can have different predictive horizons in their analysis of meme-stock returns. These findings motivate source-specific sentiment analysis, but neither study directly tests the Finnhub company-news headlines used in this project.

Historical price information may also contain predictive information. Murray, Xia, and Xiao (2024) find that machine-learning forecasts based on historical stock charts predict the cross-section of future stock returns. Tan, Roberts, and Zohren (2024) develop an end-to-end deep-learning approach for options trading. These studies use substantially more sophisticated models than the deterministic indicators in the current project. They support investigating price-derived signals but do not establish that the fixed technical score used here is predictive.

This study asks: **To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?** The primary comparison is between news-only and technical-only portfolios. A combined portfolio is included as a secondary exploratory strategy. The study does not attempt to prove that one approach is universally superior or that paper-trading returns can be reproduced in live markets.

## Literature review and research gap

The literature informs four parts of the design. First, retail options execution can involve meaningful spreads and costs. Bryzgalova et al. (2023) document the role of wholesalers and the characteristics of retail options activity. De Silva et al. (2026) show that option buyers can overpay when expected volatility is high and may not exit positions promptly after announcements. These findings support the use of ask-side entries, bid-side exits, explicit fees, slippage, and a fixed contract-selection rule.

Second, news and opinion are not a single information source. Bradley et al. (2024) show that WallStreetBets due-diligence research had different predictive value before and after the GameStop event. Antweiler and Frank (2004) and Sprenger et al. (2014) examine information in online stock discussions and microblogs. Tetlock (2007) studies the relationship between media pessimism and market behavior. Li and Li (2026) find that Google search, Twitter, and Bloomberg news sentiment have different predictive horizons in their meme-stock sample. This literature suggests that information source and time horizon should be identified precisely. The present study uses Finnhub company-news articles and does not ingest Reddit, Twitter, or StockTwits data.

Third, price-derived information may contain predictive information. Murray et al. (2024) use machine learning to forecast future stock returns from historical charts. Gu, Kelly, and Xiu (2020) provide broader evidence on machine learning in empirical asset pricing. The present study uses a fixed technical scoring rule rather than a trained neural network or an end-to-end model. Its purpose is to provide a transparent benchmark that can be reproduced and compared with a similarly bounded news score.

Fourth, financial language presents measurement challenges. Araci (2019) introduces FinBERT, a financial-domain language model for sentiment analysis. Jegadeesh and Wu (2013) study systematic content analysis of financial text. The current system does not implement FinBERT or a large language model; it uses a small, explicit phrase lexicon. This makes the scoring process transparent but less capable of understanding context, negation, sarcasm, or complex financial language.

The research gap is a controlled comparison of a timestamped company-news sentiment heuristic and a fixed technical score using the same frozen company universe and the same simulated options execution rules. The cited studies investigate options market structure, social-media information, financial text, and chart-based forecasting, but they do not directly answer this specific question for the Q1 2027 sample and protocol.

## Research question and hypotheses

**Research question:** To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?

- Null hypothesis (H0): The mean paired daily return difference between the news-only and technical-only portfolios is zero.
- Alternative hypothesis (H1): The mean paired daily return difference between the news-only and technical-only portfolios is not zero.

The alternative is two-sided because there is no justified prior assumption that either strategy must outperform the other.

## Method

### Research design and sample

The project uses a prospective, quantitative, comparative paper-trading simulation. The unit of observation is one ticker's signal and eligible option quote at a scheduled collection run. The three strategies are independent portfolios that start with the same capital and operate on the same frozen company list and collection schedule.

The repository contains a candidate list of 29 U.S.-listed companies. Before Q1 2027, the researcher will run the universe-freezing script. It screens candidates for market capitalization between USD 2 billion and USD 10 billion inclusive and average daily share volume of at least 200,000 shares. The metadata provider is Yahoo Finance. The eligible and rejected tickers, screening criteria, source metadata, and timestamp are saved in a JSON file. The eligible list is frozen before collection; companies are not silently added or replaced during the quarter. The market-cap screen is based on the metadata available at the freeze date and is not a historical daily membership reconstruction.

### Data collection and point-in-time controls

A GitHub Actions workflow is scheduled hourly on weekdays from 15:00 through 19:00 UTC. The collector checks the NYSE trading calendar and skips weekends and exchange holidays. The first successful run for a session is retained, while the daily run key makes later attempts no-ops. At each valid session, the signal cutoff is set 20 minutes before the execution collection time. The technical score uses the latest completed daily OHLCV bar and excludes the current incomplete session bar. Finnhub company-news articles are accepted only when they have a parseable timezone-aware publication timestamp no later than the signal cutoff. Undated and future-dated articles are excluded.

The Alpaca option-chain snapshot provides the latest quote and option Greeks. The quote timestamp must be after the signal cutoff, no later than the execution timestamp, and no older than the configured maximum age of 900 seconds. The selected options feed is recorded for every run. OPRA is preferred when the account has the necessary subscription and agreement; the indicative feed may be delayed and modified. A current option snapshot is not a historical quote and cannot be used to reconstruct an earlier Q1 trade.

### Standardized technical score

The technical score is calculated from completed daily bars using five components: (1) EMA(9) relative to EMA(21), worth +25 or -25; (2) closing price relative to a cumulative typical-price-volume VWAP proxy, worth +20 or -20; (3) RSI category, worth +20, +5, -5, -10, or -15 under fixed ranges; (4) relative volume of at least 1.3 times its 20-bar average combined with candle direction, worth +15 or -15; and (5) candle direction, worth +10 or -10. The raw total is divided by 90 and multiplied by 100, then bounded to the interval [-100, +100]. The VWAP measure is a cumulative daily-history proxy rather than true intraday session VWAP.

### Standardized news score

Finnhub supplies ticker-specific company-news headlines, summaries, sources, URLs, IDs, and publication times. It does not provide the sentiment score used in this experiment; the project's scoring module computes the score. A fixed lexicon assigns positive and negative phrase weights. Each article's phrase-weight sum is multiplied by two and bounded to [-100, +100]. The article is weighted by recency using a 72-hour half-life. The ticker's news score is the recency-weighted mean of eligible article scores. Duplicate articles are removed by ID, URL, or normalized headline. If no timestamped article is available before the cutoff, news is marked unavailable; the news-only and combined strategies do not open a new position on that observation. Missing news is not interpreted as neutral evidence.

### Strategy definitions and thresholds

The news-only strategy uses the news score. The technical-only strategy uses the technical score. The combined strategy uses 60% technical score and 40% news score. All scores use the same -100 to +100 scale. A score of at least +25 creates a long-call decision; a score of -25 or less creates a long-put decision; scores between those thresholds create a hold decision. The score formulas, weights, and thresholds are fixed before the first study observation.

### Option selection and execution assumptions

Eligible contracts have 30–45 calendar days to expiration, absolute delta between 0.40 and 0.60, and relative bid-ask spread no greater than 20%. The selected contract is the one closest to absolute delta 0.50, with the lower spread used as a tie-breaker. A separate Alpaca contract metadata endpoint supplies open interest, open-interest date, multiplier, size, and deliverables. New entries require open interest of at least 100 with a recent date no later than the signal cutoff, a 100 multiplier and size, and a single standard equity deliverable matching the underlying. Adjusted contracts are excluded by this metadata check.

Only long calls and long puts are simulated. Each strategy begins with USD 10,000. Each new position is sized up to 5% of current portfolio equity, subject to available cash, and no more than 10 positions may be open simultaneously. Only one option position per underlying is allowed per strategy portfolio. A standard 100-share contract multiplier is assumed; adjusted deliverables, short options, spreads, exercise, and assignment are not modeled. Entry is simulated at the ask plus 5 basis points of slippage. Exit is simulated at the bid minus 5 basis points. A fee of USD 0.65 per contract is charged on entry and exit.

Positions are closed after five NYSE sessions when a quote for the exact held option symbol is available. On the final NYSE session of Q1, the collector disables new entries and attempts to close all remaining positions using the latest valid exact-symbol bid quote. If no valid quote is available, the position remains open and is marked at its last valid bid after estimated exit slippage and fee; it is not closed using a fabricated price or an underlying-stock quote. Open positions at quarter end must be reported separately from realized trades, and any mark-to-market value must be identified as unrealized.

### Software architecture and reproducibility

The Python package contains a Finnhub news adapter, Alpaca options snapshot adapter, technical indicator and news scoring modules, a standardized score module, an options paper simulator, a three-strategy experiment runner, a SQLite research logger, a statistical analysis module, and a scheduled collector. The collector loads the frozen universe, retrieves timestamped news and completed stock bars, calculates the scores, filters option contracts, and creates JSON observations. The experiment runner updates the three portfolios and persists cash and open positions in SQLite. The database and raw observation JSON files are committed to the research branch by GitHub Actions after each successful scheduled run. The Streamlit dashboard polls the latest published JSON snapshot automatically; the browser does not need to remain open for collection.

The implementation is versioned in GitHub. Raw observations, trade logs, event logs, equity curves, and statistical outputs are retained for audit. API credentials are stored in GitHub Actions secrets and must never be committed to the repository. The scheduled workflow must be merged into the repository's default branch before GitHub will execute its scheduled trigger; the workflow checks out and commits the data to the research branch.

### Dependent variables and analysis

The primary outcome is cumulative net portfolio return relative to USD 10,000 starting capital. The primary inferential comparison is the paired daily return difference between the news-only and technical-only portfolios. Secondary outcomes are mean daily return, daily return standard deviation, percentage of positive-return days, cumulative return, maximum drawdown, number of entries and exits, and the combined strategy's results.

The analysis aligns observations by NYSE session date and calculates paired t-tests and Wilcoxon signed-rank tests for the three pairwise strategy comparisons. The final paper will report the number of paired sessions, mean paired difference, test statistics, and p-values. Confidence intervals and effect sizes should be added when calculated and checked. A single quarter offers a limited number of daily observations and may have low statistical power. A nonsignificant result will not be interpreted as proof of equivalence.

## Ethics and limitations

The study has no human participants and collects no participant personal information. It uses market and news data subject to provider terms and licensing. API keys are stored as GitHub Actions secrets and are not written into code or data records. The software does not contain a brokerage order-submission workflow; all trades are simulated.

The score rules are transparent but simplified. The news lexicon may misinterpret context, negation, sarcasm, and company-specific language. Finnhub company-news coverage is not equivalent to social-media sentiment or all market information. Daily technical indicators may lag intraday changes. The VWAP measure is a cumulative proxy. Options quotes may be delayed depending on the selected feed, and simulated fills do not reproduce queue priority, market impact, or all real execution conditions. The option snapshot may not provide open interest. The 100-share multiplier assumption excludes adjusted contracts. The quarter is short, and the fixed company sample may not represent the broader market. The system does not implement FinBERT, GPT, LSTM, or a trained end-to-end trading model; these methods are discussed only as literature context.

## Results

**To be completed only after valid Q1 2027 observations are collected and audited.** Report the frozen sample size, number of successful ticker observations, provider errors, signal counts, trades and exits by strategy, final portfolio values, cumulative net returns, daily return metrics, maximum drawdowns, open/unresolved positions, paired sample sizes, test statistics, p-values, confidence intervals, and effect sizes if calculated. Tables and figures must be generated from the retained raw observations and SQLite database. Synthetic tests and example JSON files must not be included as empirical observations.

## Discussion and conclusion

**To be completed after the results are available.** Interpret the observed strategy differences in the context of the cited literature. Distinguish company-news headlines from social-media due-diligence recommendations, and distinguish the project's fixed technical score from machine-learning chart-forecasting models. Limit conclusions to the sample, period, data feed, scoring rules, and simulation assumptions. Do not claim universal superiority, real-world profitability, or causal effects.

## References

Antweiler, W., & Frank, M. Z. (2004). Is all that talk just noise? The information content of Internet stock message boards. *The Journal of Finance, 59*(3), 1259–1294. https://doi.org/10.1111/j.1540-6261.2004.00662.x

Araci, D. (2019). FinBERT: Financial sentiment analysis with pre-trained language models. *arXiv*. https://arxiv.org/abs/1908.10063

Bradley, D., Hanousek, J., Jame, R., & Xiao, Z. (2024). Place your bets? The value of investment research on Reddit's WallStreetBets. *The Review of Financial Studies, 37*(5), 1409–1459. https://doi.org/10.1093/rfs/hhad098

Bryzgalova, S., Pavlova, A., & Sikorskaya, T. (2023). Retail trading in options and the rise of the big three wholesalers. *The Journal of Finance, 78*(6), 3465–3514. https://doi.org/10.1111/jofi.13285

Da, Z., Engelberg, J., & Gao, P. (2011). In search of attention. *The Journal of Finance, 66*(5), 1461–1499. https://doi.org/10.1111/j.1540-6261.2011.01679.x

de Silva, T., So, E. C., & Smith, K. (2026). Losing is optional: Retail option trading and expected announcement volatility. *Review of Finance, 30*(2), 489–535. https://doi.org/10.1093/rof/rfaf052

Gu, S., Kelly, B., & Xiu, D. (2020). Empirical asset pricing via machine learning. *The Review of Financial Studies, 33*(5), 2223–2273. https://doi.org/10.1093/rfs/hhaa009

Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. *Neural Computation, 9*(8), 1735–1780. https://doi.org/10.1162/neco.1997.9.8.1735

Jegadeesh, N., & Wu, D. (2013). Word power: A new approach for content analysis. *Journal of Financial Economics, 110*(3), 712–729. https://doi.org/10.1016/j.jfineco.2013.08.018

Li, J., & Li, Z. (2026). Sentiment, social media and meme stock return predictability. *Review of Behavioral Finance, 18*(2), 97–116. https://doi.org/10.1108/RBF-05-2025-0212

Murray, S., Xia, Y., & Xiao, H. (2024). Charting by machines. *Journal of Financial Economics, 153*, Article 103791. https://doi.org/10.1016/j.jfineco.2024.103791

Sprenger, T. O., Tumasjan, A., Sandner, P. G., & Welpe, I. M. (2014). Tweets and trades: The information content of stock microblogs. *European Financial Management, 20*(5), 926–957. https://doi.org/10.1111/j.1468-036X.2013.12007.x

Tan, W. L., Roberts, S., & Zohren, S. (2024). Deep learning for options trading: An end-to-end approach. In *Proceedings of the 5th ACM International Conference on AI in Finance* (pp. 487–495). https://doi.org/10.1145/3677052.3698624

Tetlock, P. C. (2007). Giving content to investor sentiment: The role of media in the stock market. *The Journal of Finance, 62*(3), 1139–1168. https://doi.org/10.1111/j.1540-6261.2007.01232.x


## Data-provider documentation (technical references)

Alpaca Markets. (n.d.). *Get option contracts*. https://docs.alpaca.markets/us/reference/get-options-contracts

Alpaca Markets. (n.d.). *Get an option contract by ID or symbol*. https://docs.alpaca.markets/us/reference/get-option-contract-symbol_or_id

Alpaca Markets. (n.d.). *Options trading*. https://docs.alpaca.markets/us/docs/options-trading

Finnhub. (n.d.). *Company news API*. https://finnhub.io/docs/api/company-news
