"""Entrypoint for the scheduled paper-trading collector."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from stock_intelligence.automated_collector import collect_and_run
result = collect_and_run()
print(json.dumps(result, indent=2, default=str))
