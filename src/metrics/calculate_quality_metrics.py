from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

from src.ingestion.validate_source_files import REQUIRED_COLUMNS
from src.quality.data_quality_checks import VALID_PAYMENT_STATUSES, is_positive_int, is_positive_number, normalize
from src.utils.config import ensure_project_dirs, get_settings
from src.utils.db import can_connect, fetch_all, table_exists
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _pct(numerator: float, denominator: float) -> float:
    return round((numerator / denominator * 100), 2) if denominator else 0.0


def _duplicate_rate(rows: list[dict[str, str]], key: str) -> tuple[int, float]:
    counts = Counter(normalize(row.get(key)) for row in rows if normalize(row.get(key)))
    duplicate_rows = sum(count - 1 for count in counts.values() if count > 1)
    return duplicate_rows, _pct(duplicate_rows, len(rows))


def calculate_quality_metrics() -> dict[str, Any]:
    settings = get_settings()
    ensure_project_dirs(settings)
    orders = _read_csv(settings.landing_dir / "orders.csv")
    order_items = _read_csv(settings.landing_dir / "order_items.csv")
    payments = _read_csv(settings.landing_dir / "payments.csv")
    rejections = _read_csv(settings.quarantine_dir / "rejected_records.csv")

    duplicate_order_count, duplicate_order_rate = _duplicate_rate(orders, "order_id")
    missing_customer_count = sum(1 for row in orders if not (row.get("customer_id") or "").strip())
    invalid_payment_count = sum(1 for row in payments if normalize(row.get("payment_status")) not in VALID_PAYMENT_STATUSES)
    invalid_item_count = sum(
        1
        for row in order_items
        if not is_positive_int(row.get("quantity")) or not is_positive_number(row.get("unit_price"))
    )
    rejected_by_reason: Counter[str] = Counter()
    for row in rejections:
        for reason in (row.get("rejection_reason") or "").split("|"):
            if reason:
                rejected_by_reason[reason] += 1

    source_rows = sum(
        max(sum(1 for _ in (settings.landing_dir / f"{table}.csv").open("r", encoding="utf-8")) - 1, 0)
        for table in REQUIRED_COLUMNS
        if (settings.landing_dir / f"{table}.csv").exists()
    )
    clean_record_percentage = _pct(max(source_rows - len(rejections), 0), source_rows)

    after_metrics = {
        "duplicate_order_rate_after": 0.0,
        "missing_customer_id_rate_after": 0.0,
        "invalid_payment_status_rate_after": 0.0,
        "invalid_price_quantity_rate_after": 0.0,
        "source": "validation candidate set",
    }
    pipeline_runtime_seconds: float | None = None

    ok, _ = can_connect(settings)
    if ok:
        try:
            if table_exists("audit", "pipeline_runs", settings):
                runtime_row = fetch_all(
                    """
                    select extract(epoch from (coalesce(ended_at, now()) - started_at))::numeric as runtime_seconds
                    from audit.pipeline_runs
                    where pipeline_run_id = %s
                    order by started_at desc
                    limit 1
                    """,
                    (settings.pipeline_run_id,),
                    settings,
                )
                if runtime_row:
                    pipeline_runtime_seconds = float(runtime_row[0]["runtime_seconds"])
            if table_exists("staging", "stg_orders", settings):
                duplicate_after_row = fetch_all(
                    """
                    with counts as (
                        select order_id, count(*) as row_count
                        from staging.stg_orders
                        group by 1
                    )
                    select coalesce(sum(row_count - 1), 0)::numeric as duplicate_rows,
                           (select count(*) from staging.stg_orders)::numeric as total_rows
                    from counts
                    where row_count > 1
                    """,
                    settings=settings,
                )[0]
                after_metrics["duplicate_order_rate_after"] = _pct(
                    float(duplicate_after_row["duplicate_rows"]),
                    float(duplicate_after_row["total_rows"]),
                )
                missing_after = fetch_all(
                    "select count(*)::numeric as missing_count, (select count(*) from staging.stg_orders)::numeric as total_rows from staging.stg_orders where customer_id is null",
                    settings=settings,
                )[0]
                after_metrics["missing_customer_id_rate_after"] = _pct(
                    float(missing_after["missing_count"]),
                    float(missing_after["total_rows"]),
                )
                after_metrics["source"] = "dbt staging models"
            if table_exists("staging", "stg_payments", settings):
                invalid_after = fetch_all(
                    """
                    select count(*)::numeric as invalid_count,
                           (select count(*) from staging.stg_payments)::numeric as total_rows
                    from staging.stg_payments
                    where payment_status not in ('paid','failed','refunded','authorized','chargeback')
                    """,
                    settings=settings,
                )[0]
                after_metrics["invalid_payment_status_rate_after"] = _pct(
                    float(invalid_after["invalid_count"]),
                    float(invalid_after["total_rows"]),
                )
        except Exception as exc:  # noqa: BLE001 - reporting should still complete
            logger.warning("Could not query dbt quality metrics: %s", exc)

    metrics = {
        "duplicate_order_count_before": duplicate_order_count,
        "duplicate_order_rate_before": duplicate_order_rate,
        "duplicate_order_rate_after": after_metrics["duplicate_order_rate_after"],
        "missing_customer_id_count_before": missing_customer_count,
        "missing_customer_id_rate_before": _pct(missing_customer_count, len(orders)),
        "missing_customer_id_rate_after": after_metrics["missing_customer_id_rate_after"],
        "invalid_payment_status_count_before": invalid_payment_count,
        "invalid_payment_status_rate_before": _pct(invalid_payment_count, len(payments)),
        "invalid_payment_status_rate_after": after_metrics["invalid_payment_status_rate_after"],
        "invalid_price_quantity_count_before": invalid_item_count,
        "invalid_price_quantity_rate_before": _pct(invalid_item_count, len(order_items)),
        "invalid_price_quantity_rate_after": after_metrics["invalid_price_quantity_rate_after"],
        "rejected_rows_by_reason": dict(sorted(rejected_by_reason.items())),
        "total_processed_rows": source_rows,
        "total_rejected_rows": len(rejections),
        "clean_record_percentage": clean_record_percentage,
        "pipeline_runtime_seconds": round(pipeline_runtime_seconds, 2) if pipeline_runtime_seconds is not None else None,
        "after_metric_source": after_metrics["source"],
    }

    report = [
        "# Data Quality Report",
        "",
        f"Pipeline run: `{settings.pipeline_run_id}`",
        "",
        "| Metric | Before cleaning | After cleaning |",
        "|---|---:|---:|",
        f"| Duplicate order rate | {metrics['duplicate_order_rate_before']}% | {metrics['duplicate_order_rate_after']}% |",
        f"| Missing customer ID rate | {metrics['missing_customer_id_rate_before']}% | {metrics['missing_customer_id_rate_after']}% |",
        f"| Invalid payment status rate | {metrics['invalid_payment_status_rate_before']}% | {metrics['invalid_payment_status_rate_after']}% |",
        f"| Invalid price/quantity rate | {metrics['invalid_price_quantity_rate_before']}% | {metrics['invalid_price_quantity_rate_after']}% |",
        "",
        f"After-cleaning source: {metrics['after_metric_source']}.",
        "",
        f"- Total processed rows: {metrics['total_processed_rows']:,}",
        f"- Total rejected-record candidates: {metrics['total_rejected_rows']:,}",
        f"- Clean record percentage: {metrics['clean_record_percentage']}%",
        f"- Pipeline runtime: {metrics['pipeline_runtime_seconds'] if metrics['pipeline_runtime_seconds'] is not None else 'available after audit run'} seconds",
        "",
        "## Rejected Rows By Reason",
        "",
        "| Rejection reason | Count |",
        "|---|---:|",
    ]
    for reason, count in metrics["rejected_rows_by_reason"].items():
        report.append(f"| {reason} | {count:,} |")
    if not metrics["rejected_rows_by_reason"]:
        report.append("| none | 0 |")

    (settings.reports_dir / "data_quality_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    logger.info("Wrote data quality report")
    return metrics


def generate_reconciliation_report() -> dict[str, Any]:
    settings = get_settings()
    ensure_project_dirs(settings)
    rows: list[dict[str, Any]] = []
    for table_name in REQUIRED_COLUMNS:
        path = settings.landing_dir / f"{table_name}.csv"
        source_count = 0
        if path.exists():
            with path.open("r", encoding="utf-8") as handle:
                source_count = max(sum(1 for _ in handle) - 1, 0)
        rows.append({"table_name": table_name, "stage_name": "source_file", "row_count": source_count, "status": "recorded"})

    rejected_rows = _read_csv(settings.quarantine_dir / "rejected_records.csv")
    rows.append({"table_name": "all_sources", "stage_name": "quarantine", "row_count": len(rejected_rows), "status": "recorded"})

    ok, _ = can_connect(settings)
    if ok:
        try:
            db_rows = fetch_all(
                """
                select table_name, stage_name, row_count, reconciliation_status as status
                from audit.row_count_reconciliation
                where pipeline_run_id = %s
                order by table_name, stage_name
                """,
                (settings.pipeline_run_id,),
                settings,
            )
            if db_rows:
                rows = db_rows

            for table_name in REQUIRED_COLUMNS:
                staging_model = f"stg_{table_name}"
                if table_exists("staging", staging_model, settings):
                    count_row = fetch_all(
                        f"select count(*) as row_count from staging.{staging_model}",
                        settings=settings,
                    )[0]
                    rows.append(
                        {
                            "table_name": table_name,
                            "stage_name": "staging_valid",
                            "row_count": count_row["row_count"],
                            "status": "recorded",
                        }
                    )

            for fact_table in [
                "fact_sales",
                "fact_payments",
                "fact_returns",
                "fact_inventory_snapshot",
                "fact_web_events",
            ]:
                if table_exists("warehouse", fact_table, settings):
                    count_row = fetch_all(
                        f"select count(*) as row_count from warehouse.{fact_table}",
                        settings=settings,
                    )[0]
                    rows.append(
                        {
                            "table_name": fact_table,
                            "stage_name": "warehouse",
                            "row_count": count_row["row_count"],
                            "status": "recorded",
                        }
                    )

            for mart_table in [
                "daily_revenue",
                "product_performance",
                "customer_lifetime_value",
                "campaign_roi",
                "payment_failure_analysis",
                "return_rate_analysis",
                "inventory_stockout_risk",
                "executive_kpi_summary",
            ]:
                if table_exists("marts", mart_table, settings):
                    count_row = fetch_all(
                        f"select count(*) as row_count from marts.{mart_table}",
                        settings=settings,
                    )[0]
                    rows.append(
                        {
                            "table_name": mart_table,
                            "stage_name": "mart",
                            "row_count": count_row["row_count"],
                            "status": "recorded",
                        }
                    )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Could not read audit reconciliation table: %s", exc)

    report = [
        "# Row Count Reconciliation",
        "",
        f"Pipeline run: `{settings.pipeline_run_id}`",
        "",
        "| Table | Stage | Row count | Status |",
        "|---|---|---:|---|",
    ]
    for row in rows:
        report.append(f"| {row['table_name']} | {row['stage_name']} | {int(row['row_count']):,} | {row['status']} |")
    (settings.reports_dir / "row_count_reconciliation.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    logger.info("Wrote row count reconciliation report")
    return {"rows": rows}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calculate data quality metrics.")
    parser.add_argument("--reconciliation", action="store_true", help="Write only row count reconciliation.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.reconciliation:
        generate_reconciliation_report()
    else:
        metrics = calculate_quality_metrics()
        metrics_path = get_settings().archive_dir / "quality_metrics.json"
        metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
