from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ScientificLogger:
    """Append structured CMF run logs for reproducible analysis."""

    def __init__(self, base_path: str | Path) -> None:
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.log_file = self.base_path / "cmf_runs.jsonl"

    def log(self, *, run_id: str, stage: str, payload: dict[str, Any]) -> Path:
        entry = {
            "timestamp_utc": datetime.now(tz=timezone.utc).isoformat(),
            "run_id": run_id,
            "stage": stage,
            "payload": payload,
        }
        with self.log_file.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return self.log_file

