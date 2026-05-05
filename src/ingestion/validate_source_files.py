from __future__ import annotations

import argparse
import csv
import json
import shutil
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from src.quality.data_quality_checks import rejection_reasons, row_identifier
from src.quality.rejected_records import build_rejection, write_rejections
from src.utils.config import ensure_project_dirs, get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

REQUIRED_COLUMNS = {
    "customers": ["customer_id", "first_name", "last_name", "email", "phone", "created_at", "status"],
    "customer_locations": ["location_id", "customer_id", "country", "state", "city", "postal_code", "effective_from"],
    "products": ["product_id", "product_name", "category_id", "supplier_id", "base_price", "active_flag"],
    "product_categories": ["category_id", "category_name", "parent_category_id"],
    "suppliers": ["supplier_id", "supplier_name", "country", "rating"],
    "orders": ["order_id", "customer_id", "order_date", "order_status", "channel", "campaign_id", "currency", "order_total"],
    "order_items": ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "discount_amount"],
    "payments": ["payment_id", "order_id", "payment_method", "payment_status", "paid_amount", "payment_date"],
    "returns": ["return_id", "order_id", "product_id", "return_quantity", "refund_amount", "return_reason", "return_date"],
    "inventory_snapshots": ["snapshot_id", "product_id", "warehouse_location", "snapshot_date", "quantity_on_hand", "reserved_quantity"],
    "marketing_campaigns": ["campaign_id", "campaign_name", "channel", "start_date", "end_date", "spend_amount"],
    "web_events": ["event_id", "customer_id", "order_id", "campaign_id", "event_type", "event_ts", "device_type"],
}


def validate_source_files(pipeline_run_id: str | None = None) -> dict[str, object]:
    settings = get_settings()
    ensure_project_dirs(settings)
    pipeline_run_id = pipeline_run_id or settings.pipeline_run_id
    rejections: list[dict[str, str]] = []
    summary: dict[str, object] = {
        "pipeline_run_id": pipeline_run_id,
        "validated_at": datetime.now(timezone.utc).isoformat(),
        "tables": {},
    }

    for table_name, required in REQUIRED_COLUMNS.items():
        path = settings.landing_dir / f"{table_name}.csv"
        table_summary = {"source_rows": 0, "rejected_rows": 0, "missing_columns": []}
        if not path.exists():
            table_summary["missing_columns"] = required
            summary["tables"][table_name] = table_summary
            logger.warning("Missing source file %s", path)
            continue

        with path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            missing = [column for column in required if column not in (reader.fieldnames or [])]
            table_summary["missing_columns"] = missing
            if missing:
                rejections.append(
                    build_rejection(
                        table_name,
                        path.name,
                        "file_header",
                        "missing_required_columns:" + ",".join(missing),
                        {"fieldnames": reader.fieldnames},
                        pipeline_run_id,
                    )
                )
                summary["tables"][table_name] = table_summary
                continue

            seen_business_keys: set[str] = set()
            duplicate_reason = f"duplicate_{table_name[:-1] if table_name.endswith('s') else table_name}"
            for row in reader:
                table_summary["source_rows"] += 1
                identifier = row_identifier(table_name, row)
                reasons = rejection_reasons(table_name, row)
                if table_name in {"orders", "customers", "payments"} and identifier:
                    normalized_id = identifier.strip().lower()
                    if normalized_id in seen_business_keys:
                        reasons.append(duplicate_reason)
                    seen_business_keys.add(normalized_id)

                if reasons:
                    table_summary["rejected_rows"] += 1
                    rejections.append(
                        build_rejection(
                            table_name,
                            path.name,
                            identifier or f"row-{table_summary['source_rows']}",
                            "|".join(sorted(set(reasons))),
                            row,
                            pipeline_run_id,
                        )
                    )

        summary["tables"][table_name] = table_summary
        logger.info(
            "Validated %s: %s source rows, %s rejected candidates",
            table_name,
            table_summary["source_rows"],
            table_summary["rejected_rows"],
        )

    rejected_path = settings.quarantine_dir / "rejected_records.csv"
    write_rejections(rejected_path, rejections)
    summary["total_rejected_rows"] = len(rejections)
    summary["rejected_records_path"] = str(rejected_path)

    reason_counts: defaultdict[str, int] = defaultdict(int)
    for rejected in rejections:
        for reason in rejected["rejection_reason"].split("|"):
            reason_counts[reason] += 1
    summary["rejection_reason_counts"] = dict(sorted(reason_counts.items()))

    summary_path = settings.quarantine_dir / "validation_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("Validation summary written to %s", summary_path)
    return summary


def create_dirs_only() -> None:
    ensure_project_dirs(get_settings())
    logger.info("Ensured local data and report directories exist.")


def clean_generated() -> None:
    settings = get_settings()
    for directory in [settings.landing_dir, settings.raw_dir, settings.quarantine_dir, settings.archive_dir]:
        if directory.exists():
            for child in directory.iterdir():
                if child.name == ".gitkeep":
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
    logger.info("Removed generated local data files.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate landing source files and write quarantine output.")
    parser.add_argument("--pipeline-run-id", default=None)
    parser.add_argument("--create-dirs-only", action="store_true")
    parser.add_argument("--clean-generated", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.create_dirs_only:
        create_dirs_only()
        return
    if args.clean_generated:
        clean_generated()
        return
    validate_source_files(args.pipeline_run_id)


if __name__ == "__main__":
    main()
