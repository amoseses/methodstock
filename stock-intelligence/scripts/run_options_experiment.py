"""Run the MethodStock options experiment from a timestamped JSON observation file.

Usage:
  python scripts/run_options_experiment.py data/research/observations.json
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from stock_intelligence.experiment import run_experiment
from stock_intelligence.statistical_analysis import compare_strategies, maximum_drawdown
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("observations", type=Path)
    parser.add_argument("--database", default=str(ROOT / "data" / "options_research.sqlite3"))
    parser.add_argument("--output", default=str(ROOT / "reports" / "research"))
    parser.add_argument("--capital", type=float, default=10_000)
    parser.add_argument("--fee-per-contract", type=float, default=0)
    parser.add_argument("--slippage-bps", type=float, default=0)
    args = parser.parse_args()

    rows = json.loads(args.observations.read_text(encoding="utf-8"))
    portfolios, equity_rows = run_experiment(
        rows, args.database, starting_cash=args.capital,
        fee_per_contract=args.fee_per_contract, slippage_bps=args.slippage_bps,
    )
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    equity = pd.DataFrame(equity_rows)
    equity.to_csv(output / "strategy_equity.csv", index=False)
    metrics, tests = compare_strategies(equity)
    metrics.to_csv(output / "strategy_metrics.csv", index=False)
    tests.to_csv(output / "paired_tests.csv", index=False)
    if not equity.empty:
        drawdowns = []
        for name, group in equity.groupby("strategy"):
            drawdowns.append({"strategy": name,
                              "maximum_drawdown_pct": maximum_drawdown(group["equity"])})
        pd.DataFrame(drawdowns).to_csv(output / "drawdowns.csv", index=False)
    print(f"Completed {len(rows)} timestamped observations.")
    print(f"Results written to {output.resolve()}")
    print("Review OPTIONS_RESEARCH_PROTOCOL.md before interpreting results.")


if __name__ == "__main__":
    main()
