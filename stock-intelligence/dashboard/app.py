import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pandas as pd
import requests
import plotly.express as px
import streamlit as st
from streamlit_autorefresh import st_autorefresh

from stock_intelligence.config import settings
from stock_intelligence.pipeline import run_scan
from stock_intelligence.experiment import run_experiment
from stock_intelligence.statistical_analysis import compare_strategies, maximum_drawdown
from stock_intelligence.universe import COMPANIES

st.set_page_config(page_title="Stock Intelligence", page_icon="📈", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1600px;}
[data-testid="stMetric"] {background: rgba(128,128,128,.08); border: 1px solid rgba(128,128,128,.18); padding: 14px 16px; border-radius: 14px;}
div[data-testid="stDataFrame"] {border-radius: 12px; overflow: hidden;}
.section-label {color: #8b93a1; font-size: .78rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase;}
.news-card {border: 1px solid rgba(128,128,128,.22); border-radius: 12px; padding: 12px 14px; margin: 8px 0;}
</style>
""", unsafe_allow_html=True)


def load_snapshot():
    path = Path(settings.reports_dir) / "latest_scan.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def scan_age_minutes(snapshot):
    if not snapshot or not snapshot.get("scanned_at"):
        return None
    try:
        scanned = pd.to_datetime(snapshot["scanned_at"], utc=True)
        return (pd.Timestamp.now(tz="UTC") - scanned).total_seconds() / 60
    except Exception:
        return None


with st.sidebar:
    st.title("Stock Intelligence")
    st.caption("29-company mid-cap candidate universe")
    st.divider()
    run_now = st.button("Run stock watchlist scan manually", type="primary", use_container_width=True)
    auto_scan = st.toggle("Auto-refresh dashboard data", value=True)
    interval_minutes = st.selectbox(
        "Dashboard refresh interval", [1, 5, 15], index=0,
        disabled=not auto_scan,
        format_func=lambda value: f"Every {value} minutes",
    )
    st.divider()
    st.markdown("**Paper portfolio rules**")
    st.write(f"Starting cash: ${settings.starting_cash:,.0f}")
    st.write(f"Max position: {settings.max_position_fraction:.0%} of equity")
    st.write(f"Maximum positions: {settings.max_open_positions}")
    st.write(f"Technical weight: {settings.combined_tech_weight:.0%}")
    st.write(f"News weight: {1 - settings.combined_tech_weight:.0%}")
    st.caption("Simulated orders only. No brokerage is connected.")
    st.caption("Price indicators use daily candles; this is periodic scanning, not tick-by-tick trading.")

snapshot = load_snapshot()
if auto_scan:
    # Refresh the view only. Scheduled GitHub Actions performs collection.
    st_autorefresh(
        interval=interval_minutes * 60 * 1000,
        limit=None,
        key="stock_intelligence_auto_refresh",
    )

if run_now:
    with st.spinner("Scanning all watchlist companies, scoring signals and news, and updating paper portfolios..."):
        try:
            snapshot = run_scan()
            st.success(
                f"Analysis complete: {len(snapshot['results'])} companies scanned. "
                "Paper portfolio updated."
            )
        except Exception as exc:
            st.error(f"Scan failed: {exc}")
            snapshot = load_snapshot()

st.title("Market overview")
st.caption("A research dashboard inspired by a stock-market watchlist: live signals, company news, and a rules-based simulated portfolio.")

results = (snapshot or {}).get("results", [])
combined_portfolio = next(
    (item for item in (snapshot or {}).get("portfolio_snapshots", []) if item.get("name") == "combined"),
    {},
)
equity = combined_portfolio.get("equity", settings.starting_cash)
cash = combined_portfolio.get("cash", settings.starting_cash)
pnl = equity - settings.starting_cash
pnl_pct = (pnl / settings.starting_cash * 100) if settings.starting_cash else 0
positions = combined_portfolio.get("open_positions", {})

metric_cols = st.columns(4)
metric_cols[0].metric("Paper portfolio value", f"${equity:,.2f}", f"{pnl_pct:+.2f}%")
metric_cols[1].metric("Available cash", f"${cash:,.2f}")
metric_cols[2].metric("Open positions", len(positions), f"of {settings.max_open_positions} max")
metric_cols[3].metric("Companies scanned", len(results), f"of {len(COMPANIES)} in universe")

# Compare the three independent paper strategies: news-only, technical-only,
# and the weighted combined strategy.
strategy_labels = {
    "news": "News-only strategy",
    "technical": "Technical-only strategy",
    "combined": "Combined strategy",
}
strategy_snapshots = {
    item.get("name"): item
    for item in (snapshot or {}).get("portfolio_snapshots", [])
}
st.markdown("#### Strategy comparison")
strategy_cols = st.columns(3)
for column, strategy_name in zip(strategy_cols, ("news", "technical", "combined")):
    strategy = strategy_snapshots.get(strategy_name, {})
    strategy_equity = strategy.get("equity", settings.starting_cash)
    strategy_return = (
        (strategy_equity / settings.starting_cash - 1) * 100
        if settings.starting_cash else 0
    )
    column.metric(
        strategy_labels[strategy_name],
        f"${strategy_equity:,.2f}",
        f"{strategy_return:+.2f}% vs. starting cash",
    )

if snapshot:
    st.caption(f"Last scan: {snapshot.get('scanned_at', 'Unknown')} · News provider: {settings.news_provider.upper()} · Paper trading only")
else:
    st.info("No stock watchlist scan has run yet. Use the manual scan button if you want to run that separate legacy stock-paper feature. The watchlist is ready, and no API key is required for Yahoo Finance price data.")

st.divider()
signal_col, news_col = st.columns([1.12, 0.88], gap="large")

with signal_col:
    st.markdown('<div class="section-label">01 / Signal monitor</div>', unsafe_allow_html=True)
    st.subheader("Technical + combined signals")
    if results:
        frame = pd.DataFrame([{
            "Ticker": row["ticker"],
            "Company": row.get("company", row["ticker"]),
            "Price": row["price"],
            "Technical": row["technical_score"],
            "News": row["news_score"],
            "Combined": row["combined_score"],
            "Action": row["signals"]["combined"]["decision"],
        } for row in results])
        frame = frame.sort_values("Combined", ascending=False)
        st.dataframe(
            frame, use_container_width=True, hide_index=True,
            column_config={
                "Price": st.column_config.NumberColumn(format="$%.2f"),
                "Technical": st.column_config.NumberColumn(format="%.0f"),
                "News": st.column_config.NumberColumn(format="%.0f"),
                "Combined": st.column_config.NumberColumn(format="%.1f"),
            },
        )
        chart = px.bar(
            frame.sort_values("Combined"), x="Combined", y="Ticker",
            color="Action", orientation="h", title="Combined signal strength",
            hover_data=["Company", "Technical", "News"],
        )
        chart.update_layout(height=520, margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.dataframe(pd.DataFrame(COMPANIES), use_container_width=True, hide_index=True)

with news_col:
    st.markdown('<div class="section-label">02 / News & catalysts</div>', unsafe_allow_html=True)
    st.subheader("Company news")
    if results:
        ticker_options = [row["ticker"] for row in results]
        selected_ticker = st.selectbox("Select a company", ticker_options)
        selected = next(row for row in results if row["ticker"] == selected_ticker)
        st.markdown(f"### {selected.get('company', selected_ticker)} ({selected_ticker})")
        news_signal = selected["signals"]["news"]
        st.metric("News sentiment score", f"{news_signal['score']:.0f}", news_signal["decision"])
        st.caption(f"{selected.get('news_status', 'unknown')} · {len(selected.get('articles', []))} articles scored")
        if selected.get("articles"):
            for article in selected["articles"][:12]:
                st.markdown('<div class="news-card">', unsafe_allow_html=True)
                st.write(article.get("headline", "Untitled article"))
                st.caption(
                    f"{article.get('source', 'Source unavailable')} · "
                    f"{article.get('published_at', '')} · Score {article.get('article_score', 0):+}"
                )
                if article.get("summary"):
                    st.write(article["summary"][:500])
                if article.get("url"):
                    st.markdown(f"[Read article]({article['url']})")
                st.markdown("</div>", unsafe_allow_html=True)
        elif settings.news_provider == "none":
            st.info("News analysis is switched off. Technical analysis still runs; enable Alpaca or Finnhub later to add news catalysts.")
        else:
            st.info("No articles were returned for this company. Check the news provider configuration or API credentials.")
        st.markdown("**Technical rationale**")
        for reason in selected.get("technical_reasons", []):
            st.write(f"• {reason}")
    else:
        st.info("Run a scan to populate company news and catalyst analysis.")

st.divider()
st.markdown('<div class="section-label">03 / Paper portfolio</div>', unsafe_allow_html=True)
st.subheader("Current positions")
if positions:
    position_rows = []
    for ticker, position in positions.items():
        last_price = position.get("last_price", position["avg_cost"])
        shares = position["shares"]
        market_value = shares * last_price
        cost_basis = shares * position["avg_cost"]
        position_rows.append({
            "Ticker": ticker, "Shares": shares, "Average cost": position["avg_cost"],
            "Last price": last_price, "Market value": market_value,
            "Unrealized P/L": market_value - cost_basis,
        })
    st.dataframe(
        pd.DataFrame(position_rows).sort_values("Market value", ascending=False),
        use_container_width=True, hide_index=True,
        column_config={
            "Shares": st.column_config.NumberColumn(format="%.4f"),
            "Average cost": st.column_config.NumberColumn(format="$%.2f"),
            "Last price": st.column_config.NumberColumn(format="$%.2f"),
            "Market value": st.column_config.NumberColumn(format="$%.2f"),
            "Unrealized P/L": st.column_config.NumberColumn(format="$%.2f"),
        },
    )
else:
    st.info("The combined strategy currently holds no stocks. It will wait for qualifying buy signals.")

trade_path = Path(settings.reports_dir) / "trades.csv"
if trade_path.exists():
    try:
        trade_frame = pd.read_csv(trade_path)
        if not trade_frame.empty and "portfolio" in trade_frame.columns:
            combined_trades = trade_frame[trade_frame["portfolio"] == "combined"].head(25)
            if not combined_trades.empty:
                st.subheader("Recent simulated trades")
                st.dataframe(
                    combined_trades[["traded_at", "ticker", "side", "shares", "price", "reason"]],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Shares": st.column_config.NumberColumn(format="%.4f"),
                        "price": st.column_config.NumberColumn(format="$%.2f"),
                    },
                )
    except (OSError, ValueError, KeyError):
        st.caption("Trade history is not available yet.")

with st.expander("Watchlist, strategy and operating notes"):
    st.write("The 29-company list is a curated mid-cap candidate universe. Company size changes over time, so the list is not a guarantee that every company currently meets the conventional $2B-$10B market-cap range.")
    st.dataframe(pd.DataFrame(COMPANIES), use_container_width=True, hide_index=True)
    st.markdown("""
**Decision process**
- Technical indicators and recent news are scored separately.
- The combined score uses the configured technical/news weighting.
- The combined paper portfolio buys only when the combined signal is BUY or STRONG_BUY.
- It sells on SELL, STRONG_EXIT, stop-loss, or take-profit conditions.
- Position size is capped as a fraction of portfolio equity; the watchlist is not bought wholesale.
- Scheduled GitHub Actions performs options research collection; this dashboard refreshes its published results.
- All orders are simulated. No broker account or real-money execution is connected.
""")

errors = (snapshot or {}).get("errors", [])
if errors:
    with st.expander(f"Data errors ({len(errors)})"):
        st.dataframe(pd.DataFrame(errors), use_container_width=True, hide_index=True)

st.caption("Research and paper-trading software only. Market data/news can be delayed, incomplete, or unavailable. A scan is not a recommendation to trade.")


st.divider()
st.markdown('<div class="section-label">04 / AP Research options experiment</div>', unsafe_allow_html=True)
st.subheader("Options research workbench")
st.warning(
    "Research mode only. This workbench does not submit orders. It requires timestamped "
    "option quotes and point-in-time news observations. Current stock prices or current "
    "option chains cannot reconstruct historical Q1 2027 trades."
)
with st.expander("Experiment protocol and data requirements"):
    st.markdown("""
    - Independent portfolios: news-only, technical-only, and 60/40 combined.
    - Signal thresholds: +25 for long calls, -25 for long puts, otherwise hold.
    - Long options only; entry at ask and exit at bid.
    - Option observations must identify the exact contract and quote timestamp.
    - See the repository files OPTIONS_RESEARCH_PROTOCOL.md and RESEARCH_OBSERVATION_SCHEMA.md.
    """)
uploaded_observations = st.file_uploader(
    "Upload timestamped research observations (JSON array)",
    type=["json"],
    help="Use the documented schema. Do not upload fabricated or illustrative values as research data.",
)
research_capital = st.number_input("Starting capital per strategy ($)", min_value=1000, value=10000, step=1000)
if uploaded_observations is not None and st.button("Run options experiment", type="primary"):
    try:
        observation_rows = json.loads(uploaded_observations.getvalue().decode("utf-8"))
        if not isinstance(observation_rows, list) or not observation_rows:
            raise ValueError("The uploaded JSON must be a non-empty array of observations.")
        research_db = str(Path(settings.database_path).with_name("options_research.sqlite3"))
        with st.spinner("Running three independent options portfolios..."):
            research_portfolios, research_equity_rows = run_experiment(
                observation_rows, research_db, starting_cash=float(research_capital)
            )
        equity_frame = pd.DataFrame(research_equity_rows)
        if equity_frame.empty:
            st.info("No portfolio observations were produced.")
        else:
            metric_frame, test_frame = compare_strategies(equity_frame)
            st.markdown("**Strategy performance**")
            st.dataframe(metric_frame, use_container_width=True, hide_index=True)
            st.markdown("**Paired statistical comparisons**")
            st.dataframe(test_frame, use_container_width=True, hide_index=True)
            st.line_chart(
                equity_frame.sort_values("timestamp").drop_duplicates(["timestamp", "strategy"], keep="last").pivot(index="timestamp", columns="strategy", values="equity")
            )
            st.caption(
                "Results reflect only the uploaded observations and the simulator assumptions. "
                "Inspect missing exits, open positions, quote quality, and aligned sample sizes."
            )
    except Exception as exc:
        st.error(f"Research experiment failed: {exc}")

research_report_dir = Path(settings.reports_dir) / "research"
if research_report_dir.exists():
    for report_name in ("research_events.csv", "option_trades.csv"):
        report_file = research_report_dir / report_name
        if report_file.exists():
            st.download_button(
                f"Download {report_name}",
                data=report_file.read_bytes(),
                file_name=report_name,
                mime="text/csv",
            )

st.divider()
st.markdown('<div class="section-label">05 / Automated Q1 options research</div>', unsafe_allow_html=True)
st.subheader("Scheduled paper-trading results")

@st.cache_data(ttl=30, show_spinner=False)
def fetch_latest_research(url):
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()

try:
    live_research = fetch_latest_research(settings.research_data_url)
except Exception as exc:
    live_research = None
    st.info("No scheduled research result is available yet. Configure the GitHub Actions secrets and freeze the company universe before collection. Feed message: " + str(exc))

if live_research:
    st.caption("Last collection: " + str(live_research.get('scanned_at', 'unknown')) + " · Signal cutoff: " + str(live_research.get('signal_cutoff', 'unknown')) + " · NYSE session: " + str(live_research.get('session_index', 'unknown')) + " · Feed: " + str(live_research.get('options_feed', 'unknown')) + " · Scoring: " + str(live_research.get('scoring_version', 'unknown')))
    if not live_research.get("paper_only", False):
        st.error("Safety check failed: remote result is not marked paper-only.")
    research_portfolios = live_research.get("portfolio_snapshots", [])
    cols = st.columns(3)
    for col, strategy_name in zip(cols, ("news", "technical", "combined")):
        item = next((x for x in research_portfolios if x.get("name") == strategy_name), {})
        col.metric(strategy_name.title() + " portfolio", "$" + format(item.get("equity", 0), ",.2f"), ("{:+.2f}%".format(item.get("return_pct", 0))))
        col.caption("Cash: $" + format(item.get("cash", 0), ",.2f") + " · Open option positions: " + str(len(item.get("open_positions", {}))))
    if live_research.get("equity_history"):
        st.markdown("**Portfolio equity history**")
        history_frame = pd.DataFrame(live_research["equity_history"])
        if {"session_date", "strategy", "equity"}.issubset(history_frame.columns):
            equity_chart = history_frame.pivot_table(
                index="session_date", columns="strategy", values="equity", aggfunc="last"
            ).sort_index()
            st.line_chart(equity_chart)
    for portfolio_item in research_portfolios:
        positions = portfolio_item.get("open_positions", {})
        if positions:
            with st.expander(portfolio_item.get("name", "strategy").title() + " open positions"):
                position_rows = []
                for option_symbol, position in positions.items():
                    position_rows.append({
                        "option_symbol": option_symbol,
                        "underlying": position.get("underlying"),
                        "type": position.get("option_type"),
                        "expiration": position.get("expiration"),
                        "strike": position.get("strike"),
                        "contracts": position.get("contracts"),
                        "entry_price": position.get("entry_price"),
                        "last_bid": position.get("last_bid"),
                        "opened_session_index": position.get("opened_session_index"),
                    })
                st.dataframe(pd.DataFrame(position_rows), use_container_width=True, hide_index=True)
    if live_research.get("latest_signals"):
        st.markdown("**Latest standardized signals**")
        st.dataframe(pd.DataFrame(live_research["latest_signals"]), use_container_width=True, hide_index=True)
    if live_research.get("metrics"):
        st.markdown("**Daily performance metrics**")
        st.dataframe(pd.DataFrame(live_research["metrics"]), use_container_width=True, hide_index=True)
    if live_research.get("paired_tests"):
        st.markdown("**Paired strategy comparisons**")
        st.dataframe(pd.DataFrame(live_research["paired_tests"]), use_container_width=True, hide_index=True)
    if live_research.get("errors"):
        with st.expander("Collection errors (" + str(len(live_research["errors"])) + ")"):
            st.dataframe(pd.DataFrame(live_research["errors"]), use_container_width=True, hide_index=True)
    st.caption("The browser polls the published GitHub research snapshot. Collection and paper execution run independently in the scheduled workflow; the browser does not need to remain open.")
