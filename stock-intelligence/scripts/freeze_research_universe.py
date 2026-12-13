"""Freeze the eligible company sample before Q1 2027 collection."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from stock_intelligence.providers import MarketData
from stock_intelligence.research_universe import screen_midcap_universe
from stock_intelligence.universe import DEFAULT_TICKERS

output = ROOT / "data" / "research" / "universe.json"
output.parent.mkdir(parents=True, exist_ok=True)
if output.exists():
    raise SystemExit(f"Refusing to overwrite frozen sample: {output}")
result = screen_midcap_universe(DEFAULT_TICKERS, MarketData())
result["eligible_tickers"] = [item["ticker"] for item in result["eligible"]]
result["source_candidate_tickers"] = DEFAULT_TICKERS
result["freeze_note"] = "Freeze once before Q1 2027; do not re-screen or replace companies during the study."
output.write_text(json.dumps(result, indent=2))
print(f"Frozen {len(result['eligible_tickers'])} eligible tickers to {output}")
if not result["eligible_tickers"]:
    raise SystemExit("No eligible tickers; review candidate list and market metadata before proceeding.")
