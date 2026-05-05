from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

from src.utils.config import ensure_project_dirs, get_settings
from src.utils.db import can_connect, get_connection
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _run_query(sql_path: Path) -> tuple[float, list[Any]]:
    sql = sql_path.read_text(encoding="utf-8")
    start = time.perf_counter()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
    elapsed_ms = (time.perf_counter() - start) * 1000
    return elapsed_ms, rows


def run_benchmark() -> dict[str, Any]:
    settings = get_settings()
    ensure_project_dirs(settings)
    sql_dir = settings.project_root / "sql" / "performance"
    ok, message = can_connect(settings)
    if not ok:
        report = [
            "# Performance Benchmark",
            "",
            "Benchmark not run because PostgreSQL is not available.",
            "",
            f"Reason: `{message}`",
            "",
            "Run `make infra-up`, `make load-raw`, and `make dbt-run`, then run `make benchmark`.",
        ]
        (settings.reports_dir / "performance_benchmark.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        logger.warning("Skipped performance benchmark: %s", message)
        return {"status": "skipped", "reason": message}

    try:
        raw_ms, _ = _run_query(sql_dir / "raw_style_revenue_query.sql")
        mart_ms, _ = _run_query(sql_dir / "mart_revenue_query.sql")
        improvement = round(((raw_ms - mart_ms) / raw_ms * 100), 2) if raw_ms else 0.0
        status = "completed"
        reason = ""
    except Exception as exc:  # noqa: BLE001
        raw_ms = 0.0
        mart_ms = 0.0
        improvement = 0.0
        status = "skipped"
        reason = str(exc)
        logger.warning("Benchmark query failed: %s", exc)

    report = [
        "# Performance Benchmark",
        "",
        f"Pipeline run: `{settings.pipeline_run_id}`",
        "",
        "| Query pattern | Execution time |",
        "|---|---:|",
        f"| Raw-style detailed query | {raw_ms:.2f} ms |",
        f"| Pre-aggregated mart query | {mart_ms:.2f} ms |",
        f"| Query performance improvement | {improvement}% |",
        "",
        "The mart query is expected to be faster because dbt pre-aggregates corrected revenue at the reporting grain. The raw-style query repeatedly casts text fields, joins raw tables, filters invalid statuses, and aggregates detailed order rows.",
    ]
    if reason:
        report.extend(["", f"Benchmark status: `{status}`", f"Reason: `{reason}`"])
    (settings.reports_dir / "performance_benchmark.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return {
        "status": status,
        "raw_style_ms": round(raw_ms, 2),
        "mart_ms": round(mart_ms, 2),
        "improvement_percentage": improvement,
        "reason": reason,
    }


def main() -> None:
    argparse.ArgumentParser(description="Run raw-vs-mart query performance benchmark.").parse_args()
    run_benchmark()


if __name__ == "__main__":
    main()
