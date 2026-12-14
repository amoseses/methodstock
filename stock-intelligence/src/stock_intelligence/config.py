import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from .universe import DEFAULT_TICKERS

load_dotenv()
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _setting(name, default):
    """Read environment variables first, then Streamlit Cloud secrets."""
    value = os.getenv(name)
    if value is not None:
        return value
    try:
        import streamlit as st
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return str(value)


def _float(name, default):
    return float(_setting(name, str(default)))


def _int(name, default):
    return int(_setting(name, str(default)))


def _tickers():
    configured = _setting("UNIVERSE_TICKERS", "")
    if configured.strip():
        return [item.strip().upper() for item in configured.split(",") if item.strip()]
    return DEFAULT_TICKERS.copy()


DEFAULT_TICKERS = _tickers()


@dataclass
class Settings:
    price_provider: str = _setting("PRICE_PROVIDER", "yfinance").lower()
    # Yahoo Finance news is attempted by default and does not require API keys.
    news_provider: str = _setting("NEWS_PROVIDER", "yahoo").lower()
    alpaca_key: str = _setting("ALPACA_API_KEY", "")
    alpaca_secret: str = _setting("ALPACA_SECRET_KEY", "")
    alpaca_feed: str = _setting("ALPACA_DATA_FEED", "iex")
    alpaca_options_feed: str = _setting("ALPACA_OPTIONS_FEED", "opra")
    alpaca_trading_base_url: str = _setting("ALPACA_TRADING_BASE_URL", "https://paper-api.alpaca.markets")
    min_option_open_interest: int = _int("MIN_OPTION_OPEN_INTEREST", 100)
    finnhub_key: str = _setting("FINNHUB_API_KEY", "")
    min_market_cap: float = _float("MIN_MARKET_CAP", 2_000_000_000)
    max_market_cap: float = _float("MAX_MARKET_CAP", 10_000_000_000)
    min_avg_volume: int = _int("MIN_AVG_DAILY_VOLUME", 200_000)
    stocks_per_run: int = _int("STOCKS_PER_RUN", 30)
    combined_tech_weight: float = _float("COMBINED_TECH_WEIGHT", 0.60)
    starting_cash: float = _float("PAPER_STARTING_CASH", 10_000)
    max_position_fraction: float = _float("MAX_POSITION_FRACTION", 0.10)
    max_open_positions: int = _int("MAX_OPEN_POSITIONS", 10)
    stop_loss_pct: float = _float("STOP_LOSS_PCT", 0.08)
    take_profit_pct: float = _float("TAKE_PROFIT_PCT", 0.18)
    slippage_bps: float = _float("SLIPPAGE_BPS", 5)
    fee_per_trade: float = _float("FEE_PER_TRADE", 0)
    option_slippage_bps: float = _float("OPTION_SLIPPAGE_BPS", 5)
    option_fee_per_contract: float = _float("OPTION_FEE_PER_CONTRACT", 0.65)
    option_max_quote_age_seconds: int = _int("OPTION_MAX_QUOTE_AGE_SECONDS", 900)
    research_branch: str = _setting("RESEARCH_BRANCH", "research/options-experiment")
    research_data_url: str = _setting("RESEARCH_DATA_URL", "https://raw.githubusercontent.com/amoseses/methodstock/research/options-experiment/stock-intelligence/data/research/latest_research.json")
    database_path: str = _setting("DATABASE_PATH", str(PROJECT_ROOT / "data" / "stock_intelligence.sqlite3"))
    reports_dir: str = _setting("REPORTS_DIR", str(PROJECT_ROOT / "reports"))
    universe_mode: str = _setting("UNIVERSE_MODE", "all_candidates").lower()


settings = Settings()
