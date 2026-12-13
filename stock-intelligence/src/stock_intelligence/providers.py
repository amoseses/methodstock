from __future__ import annotations
from datetime import datetime, timedelta, timezone
import requests
import pandas as pd
import yfinance as yf
from .config import settings

class ProviderError(RuntimeError):
    pass

def _utc_iso(dt):
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

class MarketData:
    def history(self, ticker: str, period="3mo", interval="1d") -> pd.DataFrame:
        if settings.price_provider == "alpaca":
            return self._alpaca_history(ticker, period, interval)
        return self._yf_history(ticker, period, interval)

    def _yf_history(self, ticker, period, interval):
        df = yf.Ticker(ticker).history(period=period, interval=interval, auto_adjust=True)
        if df.empty:
            raise ProviderError(f"No price history returned for {ticker}")
        df = df.rename(columns={c: c.lower() for c in df.columns})
        df.index = pd.to_datetime(df.index)
        return df[["open", "high", "low", "close", "volume"]].dropna()

    def _alpaca_history(self, ticker, period, interval):
        if not settings.alpaca_key or not settings.alpaca_secret:
            raise ProviderError("Alpaca price provider selected but API keys are missing")
        days = {"1d": 365, "1h": 30, "1Min": 7}.get(interval, 90)
        start = datetime.now(timezone.utc) - timedelta(days=days)
        timeframe = {"1d": "1Day", "1h": "1Hour", "1Min": "1Min"}.get(interval, "1Day")
        url = f"https://data.alpaca.markets/v2/stocks/{ticker}/bars"
        headers = {"APCA-API-KEY-ID": settings.alpaca_key, "APCA-API-SECRET-KEY": settings.alpaca_secret}
        params = {"timeframe": timeframe, "start": _utc_iso(start), "limit": 10000, "adjustment": "split", "feed": settings.alpaca_feed}
        r = requests.get(url, headers=headers, params=params, timeout=30)
        if not r.ok:
            raise ProviderError(f"Alpaca bars error {r.status_code}: {r.text[:300]}")
        rows = r.json().get("bars", [])
        if not rows:
            raise ProviderError(f"No Alpaca bars returned for {ticker}")
        df = pd.DataFrame(rows).rename(columns={"t": "timestamp", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
        return df.set_index("timestamp")[["open", "high", "low", "close", "volume"]].astype(float)

    def market_metadata(self, ticker):
        try:
            info = yf.Ticker(ticker).get_info()
            return {"market_cap": info.get("marketCap"),
                    "avg_volume": info.get("averageVolume") or info.get("averageDailyVolume10Day"),
                    "name": info.get("shortName") or ticker}
        except Exception:
            return {"market_cap": None, "avg_volume": None, "name": ticker}

class NewsData:
    def fetch(self, ticker: str, limit=30, as_of=None):
        provider = settings.news_provider
        if provider in ("none", "off", "disabled"):
            return []
        if provider in ("yahoo", "yfinance"):
            return self._yahoo_news(ticker, limit)
        if provider == "alpaca":
            return self._alpaca_news(ticker, limit)
        if provider == "finnhub":
            return self._finnhub_news(ticker, as_of=as_of)
        raise ProviderError(f"Unknown NEWS_PROVIDER={provider}")

    def _yahoo_news(self, ticker, limit):
        try:
            raw_articles = yf.Ticker(ticker).news or []
        except Exception as exc:
            raise ProviderError(f"Yahoo Finance news request failed for {ticker}: {exc}") from exc
        articles = []
        for item in raw_articles[:limit]:
            content = item.get("content") if isinstance(item.get("content"), dict) else item
            headline = content.get("title") or item.get("title") or ""
            if not headline:
                continue
            published = content.get("pubDate") or content.get("publishedAt") or item.get("published_at") or ""
            if not published:
                timestamp = content.get("providerPublishTime") or item.get("providerPublishTime") or item.get("published_at")
                if isinstance(timestamp, (int, float)):
                    published = datetime.fromtimestamp(timestamp, timezone.utc).isoformat()
            canonical = content.get("canonicalUrl") or item.get("canonicalUrl") or {}
            url = canonical.get("url", "") if isinstance(canonical, dict) else str(canonical or "")
            url = url or content.get("url") or item.get("link") or ""
            provider = content.get("provider") or item.get("provider") or {}
            source = (provider.get("displayName", "") if isinstance(provider, dict) else str(provider)) or item.get("publisher") or "Yahoo Finance"
            articles.append({"ticker": ticker, "headline": headline,
                "summary": content.get("summary") or item.get("summary") or "",
                "source": source, "url": url, "published_at": published,
                "id": content.get("id") or item.get("id") or ""})
        return articles

    def _alpaca_news(self, ticker, limit):
        if not settings.alpaca_key or not settings.alpaca_secret:
            raise ProviderError("Alpaca news selected but API keys are missing")
        headers = {"APCA-API-KEY-ID": settings.alpaca_key, "APCA-API-SECRET-KEY": settings.alpaca_secret}
        params = {"symbols": ticker, "limit": limit, "sort": "desc", "include_content": "true"}
        r = requests.get("https://data.alpaca.markets/v1beta1/news", headers=headers, params=params, timeout=30)
        if not r.ok:
            raise ProviderError(f"Alpaca news error {r.status_code}: {r.text[:300]}")
        return [{"ticker": ticker, "headline": a.get("headline", ""),
            "summary": a.get("summary", "") or a.get("content", ""),
            "source": a.get("source", "Alpaca"), "url": a.get("url", ""),
            "published_at": a.get("created_at", ""), "id": str(a.get("id", ""))}
            for a in r.json().get("news", [])]

    def _finnhub_news(self, ticker, as_of=None):
        if not settings.finnhub_key:
            raise ProviderError("Finnhub selected but FINNHUB_API_KEY is missing")
        cutoff = as_of or datetime.now(timezone.utc)
        if isinstance(cutoff, str):
            cutoff = datetime.fromisoformat(cutoff.replace("Z", "+00:00"))
        if cutoff.tzinfo is None:
            raise ValueError("Finnhub as_of must be timezone-aware")
        end_day = cutoff.astimezone(timezone.utc).date()
        start_day = end_day - timedelta(days=7)
        params = {"symbol": ticker, "from": start_day.isoformat(), "to": end_day.isoformat()}
        headers = {"X-Finnhub-Token": settings.finnhub_key}
        r = requests.get("https://finnhub.io/api/v1/company-news",
                         headers=headers, params=params, timeout=30)
        if not r.ok:
            raise ProviderError(f"Finnhub news error {r.status_code}: {r.text[:300]}")
        articles = []
        for a in r.json():
            published = datetime.fromtimestamp(a["datetime"], timezone.utc).isoformat() if a.get("datetime") else ""
            articles.append({"ticker": ticker, "headline": a.get("headline", ""),
                "summary": a.get("summary", ""), "source": a.get("source", "Finnhub"),
                "url": a.get("url", ""), "published_at": published,
                "id": str(a.get("id", ""))})
        return articles
