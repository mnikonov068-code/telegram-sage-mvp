from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB_PATH = ROOT / "src" / "data" / "knowledgeBase.json"


def load_kb() -> dict:
    return json.loads(KB_PATH.read_text(encoding="utf-8"))


def rules() -> dict:
    return load_kb().get("rules", {})
