from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable

from src.utils.config import Settings, get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _import_psycopg2():
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor, execute_values
    except ImportError as exc:  # pragma: no cover - dependency bootstrap path
        raise RuntimeError("psycopg2-binary is required. Run `make setup`.") from exc
    return psycopg2, RealDictCursor, execute_values


@contextmanager
def get_connection(settings: Settings | None = None):
    """Yield a PostgreSQL connection using environment-backed settings."""
    settings = settings or get_settings()
    psycopg2, _, _ = _import_psycopg2()
    conn = psycopg2.connect(**settings.psycopg2_dsn)
    try:
        yield conn
    finally:
        conn.close()


def can_connect(settings: Settings | None = None) -> tuple[bool, str]:
    try:
        with get_connection(settings) as conn:
            with conn.cursor() as cur:
                cur.execute("select 1")
                cur.fetchone()
        return True, "connected"
    except Exception as exc:  # noqa: BLE001 - used for graceful CLI output
        return False, str(exc)


def execute_sql_file(path: Path, settings: Settings | None = None) -> None:
    sql = path.read_text(encoding="utf-8")
    with get_connection(settings) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
    logger.info("Executed SQL file %s", path)


def execute_many(
    sql: str,
    rows: Iterable[dict[str, Any]],
    template: str | None = None,
    settings: Settings | None = None,
) -> int:
    _, _, execute_values = _import_psycopg2()
    materialized = list(rows)
    if not materialized:
        return 0
    with get_connection(settings) as conn:
        with conn.cursor() as cur:
            execute_values(cur, sql, materialized, template=template)
        conn.commit()
    return len(materialized)


def fetch_all(sql: str, params: tuple[Any, ...] | None = None, settings: Settings | None = None):
    _, RealDictCursor, _ = _import_psycopg2()
    with get_connection(settings) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return [dict(row) for row in cur.fetchall()]


def fetch_one(sql: str, params: tuple[Any, ...] | None = None, settings: Settings | None = None):
    rows = fetch_all(sql, params, settings)
    return rows[0] if rows else None


def table_exists(schema: str, table: str, settings: Settings | None = None) -> bool:
    row = fetch_one(
        """
        select exists (
            select 1
            from information_schema.tables
            where table_schema = %s and table_name = %s
        ) as exists
        """,
        (schema, table),
        settings,
    )
    return bool(row and row["exists"])
