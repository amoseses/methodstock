"""Durable SQLite event log and restartable paper-portfolio state."""
import json
import sqlite3
from pathlib import Path

class ResearchLogger:
    def __init__(self, database_path):
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(database_path)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS research_events (
            id INTEGER PRIMARY KEY, event_timestamp TEXT NOT NULL, ticker TEXT NOT NULL,
            strategy TEXT NOT NULL, technical_score REAL, news_score REAL,
            combined_score REAL, decision TEXT NOT NULL, news_status TEXT,
            articles_json TEXT NOT NULL, technical_inputs_json TEXT NOT NULL,
            software_version TEXT, UNIQUE(event_timestamp,ticker,strategy))""")
        self.conn.execute("""CREATE TABLE IF NOT EXISTS option_trades (
            id INTEGER PRIMARY KEY, timestamp TEXT NOT NULL, portfolio TEXT NOT NULL,
            symbol TEXT NOT NULL, underlying TEXT, side TEXT NOT NULL,
            contracts INTEGER NOT NULL, fill_price REAL NOT NULL, fees REAL NOT NULL,
            net_pnl REAL, net_return_pct REAL, reason TEXT NOT NULL,
            contract_metadata_json TEXT)""")
        self.conn.execute("""CREATE UNIQUE INDEX IF NOT EXISTS idx_option_trade_event
            ON option_trades(timestamp,portfolio,symbol,side,reason)""")
        self.conn.execute("""CREATE TABLE IF NOT EXISTS portfolio_state (
            portfolio TEXT PRIMARY KEY, cash REAL NOT NULL, positions_json TEXT NOT NULL,
            updated_at TEXT NOT NULL)""")
        self.conn.execute("""CREATE TABLE IF NOT EXISTS research_runs (
            run_key TEXT PRIMARY KEY, status TEXT NOT NULL, started_at TEXT NOT NULL,
            completed_at TEXT, error TEXT)""")
        self.conn.execute("""CREATE TABLE IF NOT EXISTS portfolio_equity (
            session_date TEXT NOT NULL, strategy TEXT NOT NULL, timestamp TEXT NOT NULL,
            session_index INTEGER NOT NULL, cash REAL NOT NULL, equity REAL NOT NULL,
            open_positions INTEGER NOT NULL,
            PRIMARY KEY(session_date,strategy))""")
        self.conn.commit()

    def log_signal(self, e):
        self.conn.execute("""INSERT OR IGNORE INTO research_events
            (event_timestamp,ticker,strategy,technical_score,news_score,combined_score,
             decision,news_status,articles_json,technical_inputs_json,software_version)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""", (
            e["event_timestamp"], e["ticker"], e["strategy"], e.get("technical_score"),
            e.get("news_score"), e.get("combined_score"), e["decision"], e.get("news_status"),
            json.dumps(e.get("articles", []), sort_keys=True, default=str),
            json.dumps(e.get("technical_inputs", {}), sort_keys=True, default=str),
            e.get("software_version", "methodstock-options-research-v2")))
        self.conn.commit()

    def log_trade(self, trade, metadata=None):
        self.conn.execute("""INSERT OR IGNORE INTO option_trades
            (timestamp,portfolio,symbol,underlying,side,contracts,fill_price,fees,
             net_pnl,net_return_pct,reason,contract_metadata_json)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", (
            trade["timestamp"], trade["portfolio"], trade["symbol"], trade.get("underlying"),
            trade["side"], trade["contracts"], trade["fill_price"], trade["fees"],
            trade.get("net_pnl"), trade.get("net_return_pct"), trade["reason"],
            json.dumps(metadata or {}, sort_keys=True, default=str)))
        self.conn.commit()

    def load_portfolio(self, name):
        row = self.conn.execute(
            "SELECT cash,positions_json FROM portfolio_state WHERE portfolio=?", (name,)
        ).fetchone()
        return None if row is None else {"cash": float(row[0]), "positions": json.loads(row[1])}

    def save_portfolio(self, name, portfolio):
        self.conn.execute("""INSERT INTO portfolio_state
            (portfolio,cash,positions_json,updated_at) VALUES (?,?,?,datetime('now'))
            ON CONFLICT(portfolio) DO UPDATE SET cash=excluded.cash,
            positions_json=excluded.positions_json, updated_at=excluded.updated_at""",
            (name, float(portfolio.cash), json.dumps(portfolio.positions, sort_keys=True, default=str)))
        self.conn.commit()

    def log_equity(self, row):
        self.conn.execute("""INSERT OR REPLACE INTO portfolio_equity
            (session_date,strategy,timestamp,session_index,cash,equity,open_positions)
            VALUES (?,?,?,?,?,?,?)""", (
            row["session_date"], row["strategy"], row["timestamp"],
            int(row["session_index"]), float(row["cash"]), float(row["equity"]),
            int(row["open_positions"])))
        self.conn.commit()

    def load_equity_history(self):
        import pandas as pd
        return pd.read_sql_query(
            "SELECT * FROM portfolio_equity ORDER BY session_date,strategy",
            self.conn
        )

    def run_completed(self, run_key):
        row = self.conn.execute("SELECT status FROM research_runs WHERE run_key=?", (run_key,)).fetchone()
        return bool(row and row[0] == "completed")

    def start_run(self, run_key, started_at):
        self.conn.execute("""INSERT INTO research_runs(run_key,status,started_at)
            VALUES (?, 'running', ?) ON CONFLICT(run_key) DO UPDATE SET
            status='running', started_at=excluded.started_at, error=NULL""", (run_key, started_at))
        self.conn.commit()

    def finish_run(self, run_key, status="completed", error=None):
        self.conn.execute("""UPDATE research_runs SET status=?, completed_at=datetime('now'),
            error=? WHERE run_key=?""", (status, error, run_key))
        self.conn.commit()

    def export_csv(self, directory):
        import pandas as pd
        target = Path(directory)
        target.mkdir(parents=True, exist_ok=True)
        for table in ("research_events", "option_trades", "portfolio_equity", "research_runs"):
            pd.read_sql_query(f"SELECT * FROM {table} ORDER BY rowid", self.conn).to_csv(
                target / f"{table}.csv", index=False)

    def close(self):
        self.conn.close()
