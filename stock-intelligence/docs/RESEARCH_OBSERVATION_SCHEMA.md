# Research observation input schema

The experiment runner accepts a JSON array. Each row represents one ticker's
decision and execution observation. The decision cutoff and option quote time
must be separate to prevent look-ahead bias.

Required fields:

- signal_timestamp: ISO-8601 timestamp (with UTC offset) when all information
  used to calculate the scores was available, normally the prior session close.
- timestamp: ISO-8601 timestamp (with UTC offset) of the eligible entry/mark
  quote, normally the next session's pre-registered execution time.
- session_index: integer incremented once per exchange trading session.
- ticker: underlying ticker.
- technical_score and news_score: numeric scores from -100 to +100.
- option_quotes: list of eligible contract quote objects.

Each option quote must contain symbol, option_type (call or put), bid and ask.
It should also include underlying, expiration, strike, delta, quote_timestamp,
open_interest, spread_pct and provider. Quote timestamps must not be later than
the row timestamp. Article publication timestamps must not be later than
signal_timestamp.

Optional fields:

- articles: original headlines with source, URL and publication timestamp.
- news_status: collector status.
- technical_inputs: indicator values used to calculate the score.
- exit_quotes: quotes for exact option symbols already held by a portfolio.

Illustrative structure (not research evidence):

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
            "quote_timestamp": "2027-01-05T10:00:00-05:00"
          }
        ],
        "exit_quotes": []
      }
    ]

Do not use illustrative data as research evidence. The collector must increment
session_index once for each actual exchange trading session and provide the
five-session exit quote for the exact option symbol. Unclosed positions require
a pre-registered end-of-study valuation or liquidation rule. Inputs should be
append-only and independently backed up.
