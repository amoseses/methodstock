"""Deterministic long-call/long-put paper execution using bid/ask quotes."""
from dataclasses import dataclass, field
from datetime import datetime, timezone

@dataclass
class OptionsPortfolio:
    name: str
    starting_cash: float = 10_000.0
    max_position_fraction: float = 0.05
    max_open_positions: int = 10
    slippage_bps: float = 0.0
    fee_per_contract: float = 0.0
    contract_multiplier: int = 100
    cash: float = field(init=False)
    positions: dict = field(default_factory=dict)
    trades: list = field(default_factory=list)

    def __post_init__(self):
        self.cash = float(self.starting_cash)

    def equity(self, quotes=None):
        quotes = quotes or {}
        marked_value = 0.0
        exit_slippage = self.slippage_bps / 10_000
        for symbol, position in self.positions.items():
            bid = float(quotes.get(symbol, {}).get("bid", position["last_bid"]))
            net_bid = max(0.0, bid * (1 - exit_slippage))
            marked_value += (
                position["contracts"] * net_bid * self.contract_multiplier
                - position["contracts"] * self.fee_per_contract
            )
        return self.cash + marked_value

    def open_long(self, contract, contracts=1, timestamp=None, session_index=None):
        symbol, ask = contract["symbol"], float(contract["ask"])
        if ask <= 0 or contracts <= 0:
            raise ValueError("Ask and contract quantity must be positive.")
        if (symbol in self.positions or any(p.get("underlying") == contract.get("underlying") for p in self.positions.values())
                or len(self.positions) >= self.max_open_positions):
            return None
        fill = ask * (1 + self.slippage_bps / 10_000)
        budget = min(self.cash, self.equity() * self.max_position_fraction)
        unit_cost = fill * self.contract_multiplier + self.fee_per_contract
        quantity = min(int(contracts), int(budget // unit_cost))
        if quantity < 1:
            return None
        fees = quantity * self.fee_per_contract
        self.cash -= quantity * fill * self.contract_multiplier + fees
        stamp = timestamp or datetime.now(timezone.utc).isoformat()
        self.positions[symbol] = {**contract, "contracts": quantity,
            "entry_price": fill, "last_bid": float(contract["bid"]),
            "opened_at": stamp, "opened_session_index": session_index, "entry_fees": fees}
        trade = {"timestamp": stamp, "portfolio": self.name, "symbol": symbol,
            "underlying": contract.get("underlying"), "side": "BUY_TO_OPEN",
            "contracts": quantity, "fill_price": fill, "fees": fees,
            "reason": "strategy_signal"}
        self.trades.append(trade)
        return trade

    def close_long(self, symbol, bid, timestamp=None, reason="scheduled_exit"):
        p = self.positions.get(symbol)
        if not p:
            return None
        bid = float(bid)
        if bid < 0:
            raise ValueError("Exit bid cannot be negative.")
        fill = bid * (1 - self.slippage_bps / 10_000)
        qty, fees = p["contracts"], p["contracts"] * self.fee_per_contract
        proceeds = qty * fill * self.contract_multiplier - fees
        self.cash += proceeds
        cost = qty * p["entry_price"] * self.contract_multiplier + p["entry_fees"]
        pnl = proceeds - cost
        stamp = timestamp or datetime.now(timezone.utc).isoformat()
        trade = {"timestamp": stamp, "portfolio": self.name, "symbol": symbol,
            "underlying": p.get("underlying"), "side": "SELL_TO_CLOSE",
            "contracts": qty, "fill_price": fill, "fees": fees, "net_pnl": pnl,
            "net_return_pct": pnl / cost * 100 if cost else 0, "reason": reason}
        self.trades.append(trade)
        del self.positions[symbol]
        return trade
