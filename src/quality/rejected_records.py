from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REJECTED_FIELDS = [
    "table_name",
    "source_file_name",
    "record_identifier",
    "rejection_reason",
    "raw_payload",
    "pipeline_run_id",
    "rejected_at",
]


def build_rejection(
    table_name: str,
    source_file_name: str,
    record_identifier: str,
    rejection_reason: str,
    row: dict[str, Any],
    pipeline_run_id: str,
) -> dict[str, str]:
    return {
        "table_name": table_name,
        "source_file_name": source_file_name,
        "record_identifier": record_identifier,
        "rejection_reason": rejection_reason,
        "raw_payload": json.dumps(row, sort_keys=True),
        "pipeline_run_id": pipeline_run_id,
        "rejected_at": datetime.now(timezone.utc).isoformat(),
    }


def write_rejections(path: Path, rows: list[dict[str, str]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REJECTED_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
