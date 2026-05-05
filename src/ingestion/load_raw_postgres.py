from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from src.ingestion.validate_source_files import REQUIRED_COLUMNS
from src.quality.rejected_records import REJECTED_FIELDS
from src.utils.config import ensure_project_dirs, get_settings
from src.utils.db import _import_psycopg2, can_connect, execute_sql_file
from src.utils.logger import get_logger

logger = get_logger(__name__)

METADATA_COLUMNS = ["source_file_name", "batch_id", "pipeline_run_id"]


def _sql_dir() -> Path:
    return get_settings().project_root / "sql"


def initialize_database() -> None:
    sql_dir = _sql_dir()
    execute_sql_file(sql_dir / "raw" / "01_create_schemas.sql")
    execute_sql_file(sql_dir / "audit" / "01_create_audit_tables.sql")
    execute_sql_file(sql_dir / "raw" / "02_create_raw_tables.sql")


def _count_csv_rows(path: Path) -> int:
    with path.open("r", newline="", encoding="utf-8") as handle:
        return max(sum(1 for _ in handle) - 1, 0)


def _chunked_reader(path: Path, table_name: str, batch_id: str, pipeline_run_id: str, chunk_size: int = 2_000):
    fieldnames = REQUIRED_COLUMNS[table_name]
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        chunk: list[tuple[str, ...]] = []
        for row in reader:
            values = [row.get(column, "") for column in fieldnames]
            values.extend([path.name, batch_id, pipeline_run_id])
            chunk.append(tuple(values))
            if len(chunk) >= chunk_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk


def _insert_raw_table(conn, table_name: str, path: Path, pipeline_run_id: str) -> int:
    _, _, execute_values = _import_psycopg2()
    columns = REQUIRED_COLUMNS[table_name] + METADATA_COLUMNS
    column_sql = ", ".join(columns)
    insert_sql = f"insert into raw.{table_name} ({column_sql}) values %s"
    batch_id = f"{pipeline_run_id}:{table_name}"
    inserted = 0
    with conn.cursor() as cur:
        cur.execute(f"delete from raw.{table_name} where pipeline_run_id = %s", (pipeline_run_id,))
        for chunk in _chunked_reader(path, table_name, batch_id, pipeline_run_id):
            execute_values(cur, insert_sql, chunk)
            inserted += len(chunk)
    return inserted


def _record_manifest(conn, table_name: str, path: Path, pipeline_run_id: str, source_rows: int) -> None:
    stat = path.stat()
    modified_at = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
    with conn.cursor() as cur:
        cur.execute(
            """
            insert into audit.source_file_manifest
                (pipeline_run_id, table_name, source_file_name, source_row_count, file_size_bytes, file_modified_at)
            values (%s, %s, %s, %s, %s, %s)
            """,
            (pipeline_run_id, table_name, path.name, source_rows, stat.st_size, modified_at),
        )


def _record_reconciliation(conn, pipeline_run_id: str, table_name: str, stage_name: str, row_count: int, status: str = "recorded") -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            insert into audit.row_count_reconciliation
                (pipeline_run_id, table_name, stage_name, row_count, reconciliation_status)
            values (%s, %s, %s, %s, %s)
            """,
            (pipeline_run_id, table_name, stage_name, row_count, status),
        )


def _load_rejected_records(conn, rejected_path: Path, pipeline_run_id: str) -> int:
    if not rejected_path.exists():
        logger.warning("No rejected records file found at %s", rejected_path)
        return 0
    inserted = 0
    with rejected_path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        with conn.cursor() as cur:
            cur.execute("delete from audit.rejected_records where pipeline_run_id = %s", (pipeline_run_id,))
            for row in reader:
                if not row:
                    continue
                raw_payload = row.get("raw_payload") or "{}"
                try:
                    parsed_payload = json.loads(raw_payload)
                except json.JSONDecodeError:
                    parsed_payload = {"raw_payload": raw_payload}
                cur.execute(
                    """
                    insert into audit.rejected_records
                        (table_name, source_file_name, record_identifier, rejection_reason, raw_payload, pipeline_run_id, rejected_at)
                    values (%s, %s, %s, %s, %s::jsonb, %s, %s)
                    """,
                    (
                        row.get("table_name"),
                        row.get("source_file_name"),
                        row.get("record_identifier"),
                        row.get("rejection_reason"),
                        json.dumps(parsed_payload),
                        row.get("pipeline_run_id") or pipeline_run_id,
                        row.get("rejected_at") or datetime.now(timezone.utc).isoformat(),
                    ),
                )
                inserted += 1
    return inserted


def load_raw_postgres(pipeline_run_id: str | None = None) -> dict[str, int]:
    settings = get_settings()
    ensure_project_dirs(settings)
    pipeline_run_id = pipeline_run_id or settings.pipeline_run_id
    ok, message = can_connect(settings)
    if not ok:
        raise RuntimeError(f"PostgreSQL is not available: {message}")

    initialize_database()
    psycopg2, _, _ = _import_psycopg2()
    counts: dict[str, int] = {}
    with psycopg2.connect(**settings.psycopg2_dsn) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                insert into audit.pipeline_runs (pipeline_run_id, started_at, status, notes)
                values (%s, clock_timestamp(), 'raw_loading', 'Local raw ingestion started')
                on conflict (pipeline_run_id)
                do update set status = excluded.status, started_at = clock_timestamp(), ended_at = null, notes = excluded.notes
                """,
                (pipeline_run_id,),
            )
            cur.execute(
                "delete from audit.source_file_manifest where pipeline_run_id = %s",
                (pipeline_run_id,),
            )
            cur.execute(
                "delete from audit.row_count_reconciliation where pipeline_run_id = %s and stage_name in ('source', 'raw', 'rejected')",
                (pipeline_run_id,),
            )

        for table_name in REQUIRED_COLUMNS:
            path = settings.landing_dir / f"{table_name}.csv"
            if not path.exists():
                logger.warning("Skipping missing source file %s", path)
                continue
            source_rows = _count_csv_rows(path)
            raw_rows = _insert_raw_table(conn, table_name, path, pipeline_run_id)
            _record_manifest(conn, table_name, path, pipeline_run_id, source_rows)
            _record_reconciliation(conn, pipeline_run_id, table_name, "source", source_rows)
            _record_reconciliation(conn, pipeline_run_id, table_name, "raw", raw_rows, "matched" if source_rows == raw_rows else "mismatch")
            counts[table_name] = raw_rows
            logger.info("Loaded raw.%s with %s rows", table_name, raw_rows)

        rejected_count = _load_rejected_records(conn, settings.quarantine_dir / "rejected_records.csv", pipeline_run_id)
        _record_reconciliation(conn, pipeline_run_id, "all_sources", "rejected", rejected_count)
        with conn.cursor() as cur:
            cur.execute(
                "update audit.pipeline_runs set status = 'raw_loaded', ended_at = clock_timestamp() where pipeline_run_id = %s",
                (pipeline_run_id,),
            )
        conn.commit()
    counts["rejected_records"] = rejected_count
    return counts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load landing CSV files into raw PostgreSQL tables.")
    parser.add_argument("--pipeline-run-id", default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    counts = load_raw_postgres(args.pipeline_run_id)
    logger.info("Raw load complete: %s", counts)


if __name__ == "__main__":
    main()
