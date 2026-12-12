"""Shared paths and serialization."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, DATA, RESULTS, EXPORTS, WEB = (
    ROOT / folder for folder in ("Raw_Data", "Processed_Data", "Results", "Exports", "docs")
)
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
for folder in (RAW, DATA, RESULTS, EXPORTS, WEB):
    folder.mkdir(exist_ok=True)


def write_json(path, value):
    path.write_text(json.dumps(value, allow_nan=False, ensure_ascii=True), encoding="utf-8")

