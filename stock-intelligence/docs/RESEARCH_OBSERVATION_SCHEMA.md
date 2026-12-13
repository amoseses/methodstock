# Research observation input schema

The experiment runner accepts a JSON array. Each row represents one ticker's decision and execution observation. The signal cutoff and option execution quote time must be separate to prevent look-ahead bias.

## Required fields
- signal_timestamp: ISO-8601 timestamp with UTC offset when all signal/news inputs were available, normally prior regular-session close.
- timestamp: ISO-8601 timestamp with UTC offset of eligible entry/mark quote, normally the next session's pre-registered execution time.
- session_index: integer incremented once per actual exchange trading session.
- ticker: underlying ticker.
- technical_score and news_score: numeric scores from -100 to +100.
- option_quotes: list of eligible contract quote objects.

Every option quote must contain symbol, option_type (call or put), bid, ask, and quote_timestamp. It should also include underlying, expiration, strike, delta, open_interest, spread_pct, and provider.

## Optional fields
- articles: original headlines with source, URL, and publication timestamp. Each publication timestamp must be no later than signal_timestamp.
- news_status: collector status.
- technical_inputs: raw indicator values used to calculate the technical score.
- exit_quotes: quote objects for exact option symbols already held by a portfolio.

## Illustrative example (not research evidence)

```json
[
  {
    "signal_timestamp": "2027-01-04T16:00:00-05:00",
    "timestamp": "2027-01-05T10:00:00-05:00",
    "session_index": 1,
    "ticker": "EXAMPLE",
    "technical_score": 40,
    "news_score": 30,
    "news_status": "ok",
    "articles": [],
    "technical_inputs": {"ema9": 101.2, "ema21": 100.4, "rsi": 57},
    "option_quotes": [
      {
        "symbol": "EXAMPLE270212C00100000",
        "option_type": "call",
        "bid": 2.10,
        "ask": 2.20,
        "underlying": "EXAMPLE",
        "expiration": "2027-02-12",
        "strike": 100,
        "delta": 0.51,
        "quote_timestamp": "2027-01-05T10:00:00-05:00",
        "open_interest": 100,
        "spread_pct": 0.045,
        "provider": "provider_name"
      }
    ],
    "exit_quotes": []
  }
]
```

This example is illustrative only and must never be included in empirical results. The collector must increment session_index once per actual exchange trading session and provide a five-session exit quote for the exact option symbol. Unclosed positions require a pre-registered end-of-study valuation/liquidation rule. Inputs should be append-only and independently backed up.

## Data quality checks
1. Confirm timezone-aware timestamps and chronological ordering.
2. Confirm signal_timestamp precedes timestamp.
3. Confirm every article was published by signal_timestamp.
4. Confirm every quote_timestamp falls between signal_timestamp and timestamp.
5. Confirm session_index follows the official exchange calendar and increments once per session.
6. Confirm bid is nonnegative, ask is positive, and ask is not below bid.
7. Confirm option symbol, underlying, expiration, strike, option type, multiplier, and deliverable.
8. Confirm score scale and scoring version.
9. Keep missing values and exclusions explicit; never silently impute or fabricate market observations.
