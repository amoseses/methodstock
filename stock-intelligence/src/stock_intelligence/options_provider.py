"""Alpaca option-chain adapter. Requires an entitled options data feed."""
from __future__ import annotations
from datetime import datetime, timezone
import re
import math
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

    def snapshots(self, underlying, limit=1000, max_total=10000):
        """Fetch paginated option-chain snapshots, capped to protect API usage."""
        output, token = [], None
        page_limit = min(max(int(limit), 1), 1000)
        while True:
            params = {"limit": page_limit, "feed": settings.alpaca_options_feed}
            if token:
                params["page_token"] = token
            payload = self._get(f"/v1beta1/options/snapshots/{underlying.upper()}", params)
            output.extend([{"symbol": symbol, **snapshot}
                           for symbol, snapshot in payload.get("snapshots", {}).items()])
            token = payload.get("next_page_token")
            if not token or len(output) >= max_total:
                return output[:max_total]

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
                      "limit": 10000, "sort": "asc", "feed": settings.alpaca_options_feed}
            if token:
                params["page_token"] = token
            payload = self._get("/v1beta1/options/bars", params)
            for symbol, bars in payload.get("bars", {}).items():
                output.setdefault(symbol, []).extend(bars)
            token = payload.get("next_page_token")
            if not token:
                return output

    def contracts(self, underlying, as_of, days_ahead=90):
        """Fetch contract master metadata, including OI and deliverables."""
        from datetime import timedelta
        start = as_of.date()
        end = start + timedelta(days=days_ahead)
        output, token = [], None
        while True:
            params = {
                "underlying_symbols": underlying.upper(),
                "status": "active",
                "expiration_date_gte": start.isoformat(),
                "expiration_date_lte": end.isoformat(),
                "show_deliverables": "true",
                "limit": 10000,
            }
            if token:
                params["page_token"] = token
            response = self.session.get(
                settings.alpaca_trading_base_url.rstrip("/") + "/v2/options/contracts",
                headers=self.headers, params=params, timeout=30,
            )
            if not response.ok:
                raise OptionsDataError(
                    f"Alpaca contract metadata request failed ({response.status_code}): {response.text[:300]}"
                )
            payload = response.json()
            output.extend(payload.get("option_contracts", []))
            token = payload.get("next_page_token")
            if not token:
                return output

    @staticmethod
    def is_standard_contract(metadata, underlying):
        """Require a standard 100-share, single-equity deliverable."""
        try:
            if int(float(metadata.get("multiplier", 0))) != 100:
                return False
            if int(float(metadata.get("size", 0))) != 100:
                return False
            deliverables = metadata.get("deliverables") or []
            if len(deliverables) != 1:
                return False
            item = deliverables[0]
            return (
                item.get("type") == "equity"
                and item.get("symbol") == underlying.upper()
                and float(item.get("amount", 0)) == 100.0
                and not item.get("delayed_settlement", False)
            )
        except (TypeError, ValueError):
            return False

    @staticmethod
    def _quote(snapshot):
        quote = snapshot.get("latestQuote") or snapshot.get("latest_quote") or {}
        greeks = snapshot.get("greeks") or {}
        bid, ask = quote.get("bp", quote.get("bid_price")), quote.get("ap", quote.get("ask_price"))
        if bid is None or ask is None:
            return None
        try:
            bid, ask = float(bid), float(ask)
        except (TypeError, ValueError):
            return None
        if not math.isfinite(bid) or not math.isfinite(ask) or bid < 0 or ask <= 0 or ask < bid:
            return None
        bid_size = quote.get("bs", quote.get("bid_size"))
        ask_size = quote.get("as", quote.get("ask_size"))
        try:
            if bid_size is not None and float(bid_size) <= 0:
                return None
            if ask_size is not None and float(ask_size) <= 0:
                return None
        except (TypeError, ValueError):
            return None
        stamp = quote.get("t") or quote.get("timestamp")
        if not stamp:
            return None
        return {"symbol": snapshot.get("symbol"), "bid": bid, "ask": ask,
                "bid_size": bid_size, "ask_size": ask_size,
                "mid": (bid + ask) / 2, "quote_timestamp": stamp,
                "delta": greeks.get("delta"),
                # Alpaca's documented option snapshot schema does not promise open interest.
                "open_interest": snapshot.get("openInterest"),
                "implied_volatility": snapshot.get("impliedVolatility"),
                "feed": settings.alpaca_options_feed}

    def eligible_contracts(self, underlying, as_of, min_dte=30, max_dte=45,
                           target_delta=0.50, max_spread_pct=0.20,
                           min_open_interest=None, option_type=None):
        rows = []
        for snapshot in self.snapshots(underlying):
            symbol = snapshot.get("symbol", "")
            match = re.fullmatch(r"[A-Z]{1,6}(\d{6})([CP])(\d{8})", symbol)
            if not match:
                continue
            expiry = datetime.strptime(match.group(1), "%y%m%d").date()
            dte = (expiry - as_of.date()).days
            if not min_dte <= dte <= max_dte:
                continue
            kind = "call" if match.group(2) == "C" else "put"
            if option_type and kind != option_type:
                continue
            quote = self._quote(snapshot)
            if not quote or quote["delta"] is None:
                continue
            spread = (quote["ask"] - quote["bid"]) / quote["mid"] if quote["mid"] else 1
            oi = quote["open_interest"]
            if abs(abs(float(quote["delta"])) - target_delta) > 0.10 or spread > max_spread_pct:
                continue
            # Open interest is not a guaranteed snapshot field. Apply the filter only
            # when a provider supplies it; do not reject every contract on missing OI.
            if min_open_interest is not None and oi is not None and int(oi) < min_open_interest:
                continue
            quote_stamp = datetime.fromisoformat(quote["quote_timestamp"].replace("Z", "+00:00"))
            if quote_stamp.tzinfo is None:
                continue
            rows.append({**quote, "underlying": underlying.upper(),
                "expiration": expiry.isoformat(), "dte": dte, "option_type": kind,
                "strike": int(match.group(3)) / 1000, "spread_pct": spread})
        return sorted(rows, key=lambda x: abs(abs(float(x["delta"])) - target_delta))
