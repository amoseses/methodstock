# Research observation input schema

The experiment runner accepts a JSON array. Each row is one ticker/decision
observation with point-in-time data and real option quotes captured at the
pre-registered execution timestamp.

Required fields:

- timestamp: ISO-8601 timestamp including UTC offset.
- ticker: underlying ticker.
- technical_score: numeric score from -100 to +100.
- news_score: numeric score from -100 to +100.
- option_quotes: list of eligible contract quote objects.

Each option quote must contain symbol, option_type (call or put), bid, ask,
and may include underlying, expiration, strike, delta, quote_timestamp,
open_interest, spread_pct and provider.

Optional fields:

- articles: original headlines with source, URL and publication timestamp.
- news_status: collector status.
- technical_inputs: indicator values used to calculate the score.
- exit_quotes: quotes for exact option symbols already held by a portfolio.

Example structure (illustrative values only):

    [
      {
        "timestamp": "2027-01-05T15:00:00-05:00",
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
            "quote_timestamp": "2027-01-05T15:00:00-05:00"
          }
        ],
        "exit_quotes": []
      }
    ]

Do not use illustrative data as research evidence. The runner's holding
duration currently uses elapsed calendar days; production collection must
supply exit quotes using an exchange-session calendar and a pre-registered
exit rule. The input should be append-only and independently backed up.
