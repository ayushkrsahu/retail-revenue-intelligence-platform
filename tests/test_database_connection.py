import pytest

from src.utils.db import can_connect, fetch_all, table_exists


def test_database_connection_works_when_postgres_is_running() -> None:
    ok, message = can_connect()
    if not ok:
        pytest.skip(f"PostgreSQL is not running: {message}")
    assert ok


def test_no_invalid_payment_statuses_after_staging() -> None:
    ok, message = can_connect()
    if not ok:
        pytest.skip(f"PostgreSQL is not running: {message}")
    if not table_exists("staging", "stg_payments"):
        pytest.skip("staging.stg_payments does not exist. Run dbt first.")
    rows = fetch_all(
        """
        select count(*) as invalid_count
        from staging.stg_payments
        where payment_status not in ('paid','failed','refunded','authorized','chargeback')
        """
    )
    assert rows[0]["invalid_count"] == 0


def test_no_duplicate_cleaned_orders() -> None:
    ok, message = can_connect()
    if not ok:
        pytest.skip(f"PostgreSQL is not running: {message}")
    if not table_exists("staging", "stg_orders"):
        pytest.skip("staging.stg_orders does not exist. Run dbt first.")
    rows = fetch_all(
        """
        select coalesce(sum(row_count - 1), 0) as duplicate_rows
        from (
            select order_id, count(*) as row_count
            from staging.stg_orders
            group by 1
        ) duplicates
        where row_count > 1
        """
    )
    assert rows[0]["duplicate_rows"] == 0


def test_no_negative_net_revenue() -> None:
    ok, message = can_connect()
    if not ok:
        pytest.skip(f"PostgreSQL is not running: {message}")
    if not table_exists("marts", "daily_revenue"):
        pytest.skip("marts.daily_revenue does not exist. Run dbt first.")
    rows = fetch_all("select count(*) as negative_rows from marts.daily_revenue where corrected_net_revenue < 0")
    assert rows[0]["negative_rows"] == 0


def test_marts_return_rows() -> None:
    ok, message = can_connect()
    if not ok:
        pytest.skip(f"PostgreSQL is not running: {message}")
    if not table_exists("marts", "executive_kpi_summary"):
        pytest.skip("marts.executive_kpi_summary does not exist. Run dbt first.")
    rows = fetch_all("select count(*) as row_count from marts.executive_kpi_summary")
    assert rows[0]["row_count"] > 0
