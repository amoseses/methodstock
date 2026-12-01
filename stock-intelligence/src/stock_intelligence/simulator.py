from dataclasses import dataclass, field
from datetime import datetime, timezone

from .config import settings


@dataclass
class Portfolio:
    name: str
    cash: float = field(default_factory=lambda: settings.starting_cash)
    positions: dict = field(default_factory=dict)

    def value(self, prices=None):
        prices = prices or {}
        return self.cash + sum(
            position["shares"] * prices.get(ticker, position.get("last_price", position["avg_cost"]))
            for ticker, position in self.positions.items()
        )

    def mark_and_trade(self, ticker, price, decision, store=None):
        """Apply one signal to a simulated position; never submits a real order."""
        if price is None or price <= 0:
            return

        now = datetime.now(timezone.utc).isoformat()
        position = self.positions.get(ticker)
        if position:
            position["last_price"] = float(price)

        stop = position and price <= position["avg_cost"] * (1 - settings.stop_loss_pct)
        take = position and price >= position["avg_cost"] * (1 + settings.take_profit_pct)
        side = None
        reason = ""

        if position and (decision in ("SELL", "STRONG_EXIT") or stop or take):
            side = "SELL"
            if decision in ("SELL", "STRONG_EXIT"):
                reason = "signal"
            elif stop:
                reason = "stop_loss"
            else:
                reason = "take_profit"
            shares = position["shares"]
            fill = price * (1 - settings.slippage_bps / 10000)
            fees = settings.fee_per_trade
            self.cash += shares * fill - fees
            del self.positions[ticker]

        elif not position and decision in ("BUY", "STRONG_BUY"):
            if len(self.positions) >= settings.max_open_positions:
                return
            equity = self.value({ticker: price})
            budget = min(self.cash, equity * settings.max_position_fraction)
            fill = price * (1 + settings.slippage_bps / 10000)
            fees = settings.fee_per_trade
            shares = max(0, (budget - fees) / fill)
            if shares <= 0:
                return
            self.cash -= shares * fill + fees
            self.positions[ticker] = {
                "shares": shares,
                "avg_cost": fill,
                "last_price": float(price),
            }
            side, reason = "BUY", "signal"
        else:
            return

        trade = {
            "traded_at": now, "portfolio": self.name, "ticker": ticker,
            "side": side, "shares": shares, "price": fill,
            "fees": fees, "reason": reason,
        }
        if store:
            store.save_trade(trade)
