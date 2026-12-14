"""Entrypoint for the scheduled paper-only research collector."""
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from stock_intelligence.automated_collector import collect_and_run, RESEARCH_DIR

try:
    result = collect_and_run()
    print(json.dumps(result, indent=2, default=str))
except Exception as exc:
    error_dir = RESEARCH_DIR / "errors"
    error_dir.mkdir(parents=True, exist_ok=True)
    error_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "failed",
        "error_type": type(exc).__name__,
        "message": str(exc),
        "traceback": traceback.format_exc(),
    }
    error_path = error_dir / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".json")
    error_path.write_text(json.dumps(error_record, indent=2))
    print(json.dumps(error_record, indent=2))
    raise
