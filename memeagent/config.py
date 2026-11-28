import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load_risk():
    path = ROOT / "config" / "risk.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)
