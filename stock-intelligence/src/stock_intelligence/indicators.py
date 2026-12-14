import numpy as np
import pandas as pd
from .score_standard import clamp_score, SCORING_VERSION

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy().sort_index()
    for col in ["open", "high", "low", "close", "volume"]:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    x["ema9"] = x["close"].ewm(span=9, adjust=False).mean()
    x["ema21"] = x["close"].ewm(span=21, adjust=False).mean()
    delta = x["close"].diff()
    gain, loss = delta.clip(lower=0), -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    avg_loss = loss.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    x["rsi"] = 100 - (100 / (1 + rs))
    typical = (x["high"] + x["low"] + x["close"]) / 3
    x["vwap"] = (typical * x["volume"]).cumsum() / x["volume"].replace(0, np.nan).cumsum()
    x["volume_avg20"] = x["volume"].rolling(20, min_periods=5).mean()
    x["volume_ratio"] = x["volume"] / x["volume_avg20"]
    x["body_pct"] = (x["close"] - x["open"]) / x["open"].replace(0, np.nan)
    return x

def score_technical(df: pd.DataFrame):
    x = add_indicators(df)
    if len(x) < 25:
        raise ValueError("Need at least 25 completed daily bars for technical scoring")
    row = x.iloc[-1]
    components = {}
    reasons = []
    components["ema_trend"] = 25 if row.ema9 > row.ema21 else -25
    reasons.append("EMA9 above EMA21" if components["ema_trend"] > 0 else "EMA9 below EMA21")
    components["price_vs_vwap"] = 20 if row.close > row.vwap else -20
    reasons.append("close above rolling VWAP proxy" if components["price_vs_vwap"] > 0 else "close below rolling VWAP proxy")
    rsi = float(row.rsi) if pd.notna(row.rsi) else 50.0
    if 50 <= rsi <= 68: components["rsi"] = 20
    elif rsi > 75: components["rsi"] = -10
    elif rsi < 30: components["rsi"] = 5
    elif rsi < 45: components["rsi"] = -15
    elif rsi > 68: components["rsi"] = 5
    else: components["rsi"] = -5
    reasons.append(f"RSI component {components['rsi']:+d} (RSI={rsi:.1f})")
    volume_ratio = float(row.volume_ratio) if pd.notna(row.volume_ratio) else 1.0
    components["relative_volume_candle"] = ((15 if row.close > row.open else -15) if volume_ratio >= 1.3 else 0)
    if components["relative_volume_candle"]:
        reasons.append("relative volume >= 1.3x confirms candle direction")
    components["candle_direction"] = 10 if row.close > row.open else -10
    reasons.append("latest completed candle closed green" if components["candle_direction"] > 0 else "latest completed candle closed red")
    raw = sum(components.values())
    score = clamp_score(raw / 90.0 * 100.0)
    return {"technical_score": score, "scoring_version": SCORING_VERSION,
            "technical_components": components, "price": float(row.close),
            "rsi": None if pd.isna(row.rsi) else float(row.rsi),
            "ema9": float(row.ema9), "ema21": float(row.ema21), "vwap": float(row.vwap),
            "volume_ratio": None if pd.isna(row.volume_ratio) else float(row.volume_ratio),
            "reasons": reasons, "history": x}
