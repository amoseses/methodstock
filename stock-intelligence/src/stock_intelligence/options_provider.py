"""Alpaca options data adapter. No fabricated or underlying-stock substitute quotes."""
from __future__ import annotations
from datetime import datetime, timezone
import re
import requests
from .config import settings

class OptionsDataError(RuntimeError):
    pass

class AlpacaOptionsData:
    BASE_URL = "https://data.alpaca.markets"
    def __init__(self, session=None):
        if not settings.alpaca_key or not settings.alpaca_secret:
            raise OptionsDataError("Options data require ALPACA_API_KEY and ALPACA_SECRET_KEY.")
        self.session = session or requests.Session()
        self.headers = {"APCA-API-KEY-ID": settings.alpaca_key,
                        "APCA-API-SECRET-KEY": settings.alpaca_secret}

    def _get(self, path, params=None):
        response = self.session.get(self.BASE_URL + path, headers=self.headers,
                                    params=params or {}, timeout=30)
        if not response.ok:
            raise OptionsDataError(f"Alpaca options request failed ({response.status_code}): {response.text[:300]}")
        return response.json()

    def snapshots(self, underlying, limit=1000):
        payload = self._get(f"/v1beta1/options/snapshots/{underlying.upper()}",
                            {"limit": min(max(int(limit), 1), 1000)})
        return [{"symbol": symbol, **snapshot}
                for symbol, snapshot in payload.get("snapshots", {}).items()]

    def historical_bars(self, option_symbols, start, end, timeframe="1Day"):
        if not option_symbols:
            return {}
        if start.tzinfo is None or end.tzinfo is None:
            raise ValueError("Historical options start/end must be timezone-aware.")
        output, token = {}, None
        while True:
            params = {"symbols": ",".join(option_symbols), "timeframe": timeframe,
                      "start": start.astimezone(timezone.utc).isoformat(),
                      "end": end.astimezone(timezone.utc).isoformat(),
                      "limit": 10000, "sort": "asc"}
            if token:
                params["page_token"] = token
            payload = self._get("/v1beta1/options/bars", params)
            for symbol, bars in payload.get("bars", {}).items():
                output.setdefault(symbol, []).extend(bars)
            token = payload.get("next_page_token")
            if not token:
                return output

    @staticmethod
    def _quote(snapshot):
        quote = snapshot.get("latestQuote") or snapshot.get("latest_quote") or {}
        greeks = snapshot.get("greeks") or {}
        bid = quote.get("bp", quote.get("bid_price"))
        ask = quote.get("ap", quote.get("ask_price"))
        if bid is None or ask is None:
            return None
        try:
            bid, ask = float(bid), float(ask)
        except (TypeError, ValueError):
            return None
        if bid < 0 or ask <= 0 or ask < bid:
            return None
        return {"symbol": snapshot.get("symbol"), "bid": bid, "ask": ask,
                "mid": (bid + ask) / 2, "quote_timestamp": quote.get("t") or quote.get("timestamp"),
                "delta": greeks.get("delta"), "open_interest": snapshot.get("openInterest"),
                "volume": (snapshot.get("dailyBar") or {}).get("v")}

    def eligible_contracts(self, underlying, as_of, min_dte=30, max_dte=45,
                           target_delta=0.50, max_spread_pct=0.20,
                           min_open_interest=1):
        rows = []
        for snapshot in self.snapshots(underlying):
            symbol = snapshot.get("symbol", "")
            match = re.fullmatch(r"[A-Z]{1,6}(\d{6})([CP])(\d{8})", symbol)
            if not match:
                continue
            from datetime import datetime
            expiry = datetime.strptime(match.group(1), "%y%m%d").date()
            dte = (expiry - as_of.date()).days
            if not min_dte <= dte <= max_dte:
                continue
            quote = self._quote(snapshot)
            if not quote or quote["delta"] is None:
                continue
            spread = (quote["ask"] - quote["bid"]) / quote["mid"] if quote["mid"] else 1
            oi = quote["open_interest"]
            if abs(abs(float(quote["delta"])) - target_delta) > 0.10 or spread > max_spread_pct:
                continue
            if oi is None or int(oi) < min_open_interest:
                continue
            rows.append({**quote, "underlying": underlying.upper(),
                         "expiration": expiry.isoformat(), "dte": dte,
                         "option_type": "call" if match.group(2) == "C" else "put",
                         "strike": int(match.group(3)) / 1000, "spread_pct": spread})
        return sorted(rows, key=lambda x: abs(abs(float(x["delta"])) - target_delta))
