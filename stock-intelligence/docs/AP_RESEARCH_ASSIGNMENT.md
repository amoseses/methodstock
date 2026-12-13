# AP Research Assignment Package

**Working title:** Comparing News-Sentiment and Technical-Signal Strategies in Simulated Options Trading  
**Study period:** Q1 2027  
**Status:** Prospective protocol. Q1 2027 has not occurred as of December 12, 2026; no results are reported.

## Research question
To what extent do news-sentiment-based and technical-signal-based strategies differ in net simulated returns when trading long options on eligible U.S. mid-cap companies during Q1 2027?

The primary comparison is news-only versus technical-only. A combined strategy (60% technical score, 40% news score) is a secondary exploratory arm.

## Introduction (proposal section)
Options provide leveraged exposure to changes in an underlying stock price, but their value is also affected by time to expiration, volatility, and transaction costs. Therefore, a strategy can identify the direction of a stock imperfectly and still lose money on the option contract. This study compares two sources of trading information—company-news sentiment and technical signals—using the same simulated options execution framework. The purpose is to measure whether the two signal types produce different simulated portfolio outcomes under fixed and transparent assumptions, not to recommend trades or establish a profitable trading system.

The topic is relevant because retail participation in options has increased and options can carry substantial indirect trading costs. Bryzgalova et al. (2023) document that retail options trading represented more than 60% of total U.S. options market volume in their sample. They also report that retail traders often preferred cheaper, short-dated contracts, which could have material quoted spreads. These findings make it important to include realistic execution prices rather than assume every trade occurs at the midpoint or without costs. Research on online investment commentary also cautions against assuming that social or opinion-based recommendations remain informative over time. Bradley et al. (2024) find that WallStreetBets due-diligence recommendations predicted returns before the GameStop event, but that this predictability was eliminated afterward. In contrast, Murray et al. (2024) find that machine-learning forecasts based on historical stock performance contain information about the cross-section of future stock returns. These studies motivate a controlled comparison, but none directly answers whether a simple news-sentiment score or a fixed technical score produces better net simulated options returns in a short Q1 2027 sample.

## Research gap
Existing research examines retail options trading costs, the changing informativeness of online investment research, and the predictive content of historical price patterns. However, these topics are generally examined separately and often use different samples, time periods, assets, and outcome measures. This project compares two signal categories on the same frozen company universe and applies the same option-selection, capital, execution, and holding-period rules. It does not claim to establish a universal ranking of sentiment and technical analysis. It addresses a limited, time-bounded comparison in a defined mid-cap sample using a reproducible paper simulation.

## Methodology (proposal section)

### Design and sample
The study uses a quantitative, comparative, prospective simulation. It does not recruit human participants, conduct surveys, or place real-money orders. Before Q1 begins, a predefined candidate list will be screened using market capitalization between **$2 billion and $10 billion inclusive** and average daily share volume of at least **200,000**. The eligible and rejected lists, metadata, criteria, and screening timestamp will be saved. The sample will be frozen before the observation period; companies will not be silently added or removed during Q1. A company may be excluded from an individual trading observation if no eligible option contract or valid point-in-time data is available, but the reason must be logged.

### Data collection and timing
Each observation records a signal cutoff, normally the prior regular-session close, and the next-session option execution quote time. All news articles used in a score must have been published no later than the signal cutoff. Technical inputs must be calculated only from price and volume information available by that cutoff. The option quote used for entry must be timestamped no earlier than the signal cutoff and no later than the declared execution time. Timestamps must include a UTC offset.

The repository accepts timestamped JSON observations, logs signals and trades to SQLite, and exports CSV records. Its Alpaca adapter supports option snapshots and historical option bars, subject to data-provider access and entitlement. The repository does **not** yet provide a fully unattended, persistent collector or a point-in-time historical news archive. Therefore, observations must be collected prospectively or sourced from properly licensed point-in-time archives. Current snapshots must not be presented as historical Q1 2027 data.

### Strategy rules
Each observation contains a technical score and a news score, each expected on a scale from -100 to +100. News-only uses the news score; technical-only uses the technical score; combined uses 0.60 × technical score + 0.40 × news score. A score of +25 or greater produces a long-call decision; a score of -25 or less produces a long-put decision; scores between those thresholds produce a hold decision. Thresholds and weights must be frozen before collection and not tuned after viewing results.

The current experiment runner receives technical_score and news_score as inputs; it does not itself calculate or independently validate the underlying score-generation algorithms. The existing application describes its news score as a transparent keyword-based heuristic, not a trained financial-language model. The technical-score formula and normalization must be documented, tested, and frozen before the first observation. The project must not claim that the current scores are machine-learning model outputs.

### Option selection and execution
The options adapter screens contracts with 30–45 days to expiration, absolute delta within 0.10 of 0.50, relative bid/ask spread no greater than 20%, and known open interest meeting the configured minimum. Only long calls and long puts are modeled. The simulator enters at the ask and exits at the bid, adjusted by configured slippage and per-contract fees. Each strategy starts with $10,000, limits each position to 5% of current portfolio equity, and allows no more than 10 open positions. These are research-runner settings and are distinct from the general dashboard's stock-paper-trading settings.

Each underlying may have only one open option position per portfolio at a time. A position is eligible for exit after five exchange sessions have elapsed. The collector must increment session_index once per actual exchange trading session and supply an exit quote for the exact held option symbol. If an exit quote is missing, the position must remain unresolved until a pre-registered and consistently applied end-of-study valuation/liquidation rule is applied. Adjusted contracts must be excluded unless their deliverables are explicitly modeled.

### Outcomes and analysis
The primary outcome is the difference in net cumulative portfolio return between news-only and technical-only strategies, relative to starting capital. Secondary outcomes include mean daily return, daily-return standard deviation, positive-day frequency, maximum drawdown, and combined-strategy performance. Daily returns will be calculated from aligned end-of-session equity values. Comparisons will use only dates observed for both strategies. A paired t-test and Wilcoxon signed-rank test will be reported where sample size and data conditions permit. Report paired sample size, mean paired difference, test statistics, and p-values. Include confidence intervals and effect sizes when supportable. A quarter is a short period and may have low statistical power; a nonsignificant p-value will not be interpreted as proof that the strategies are equivalent.

## Logistics and feasibility
The project uses Python, the MethodStock repository, Streamlit, SQLite, CSV exports, and an options-data provider with appropriate entitlement. Development and testing can occur before Q1 using synthetic test fixtures only; synthetic observations must never be mixed with research observations. Before collection, validate API access, timestamps, contract-symbol parsing, option quote fields, exchange-session indexing, and backups. Raw observations and the SQLite database must be backed up daily. Final analysis must be run from the frozen raw dataset and a recorded software commit.

The study is feasible as a paper simulation, but depends on data-provider access and reliable point-in-time data. The repository is not yet an unattended production collector, and Streamlit Community Cloud local storage may be ephemeral. Persistent storage and scheduled collection must be configured before relying on the system for Q1 data retention.

## Ethics and risk management
No human subjects are recruited and no personally identifiable participant data are collected. Market and public-news data remain subject to provider terms and licensing. API credentials must be stored in environment variables or platform secrets and never committed to GitHub. The simulator does not connect to a brokerage and must not place real orders. The research will not claim that the strategy is safe, profitable, or suitable for investors. Raw observations, exclusions, scoring rules, and code version will be retained to reduce selective reporting. Synthetic test data will be labeled and excluded from empirical results. Missing data, failed observations, and unfavorable outcomes will be reported. This is an academic comparison, not investment advice.

## Pre-registration checklist
Before the first Q1 observation, archive a dated copy of: (1) this protocol and final research question; (2) frozen ticker list and screening metadata; (3) news and technical scoring formulas, normalization, and missing-data rules; (4) thresholds and weights; (5) contract filters, starting capital, position sizing, fees, slippage, and holding period; (6) observation schedule, timezone, exchange calendar, and end-of-study rule; (7) statistical analysis plan and exclusion criteria; and (8) software commit and dependency versions. Any change after collection begins must be dated, justified, and identified as a protocol deviation.

## Results status
No empirical findings are reported. Q1 2027 has not occurred as of December 12, 2026. Complete the results section only after valid observations are collected, quality-checked, and analyzed. Do not insert synthetic or illustrative values as findings.

## References
Bradley, D., Hanousek, J., Jame, R., & Xiao, Z. (2024). Place your bets? The value of investment research on Reddit’s WallStreetBets. *The Review of Financial Studies, 37*(5), 1409–1459. https://doi.org/10.1093/rfs/hhad098

Bryzgalova, S., Pavlova, A., & Sikorskaya, T. (2023). Retail trading in options and the rise of the big three wholesalers. *The Journal of Finance, 78*(6), 3465–3514. https://doi.org/10.1111/jofi.13285

Murray, S., Xia, Y., & Xiao, H. (2024). Charting by machines. *Journal of Financial Economics, 153*, 103791. https://doi.org/10.1016/j.jfineco.2024.103791
