from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from src.quality.data_quality_checks import normalize
from src.utils.config import ensure_project_dirs, get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _money(value: str | None) -> float:
    try:
        return float((value or "0").strip())
    except ValueError:
        return 0.0


def _pct(numerator: float, denominator: float) -> float:
    return round(numerator / denominator * 100, 2) if denominator else 0.0


def calculate_business_metrics() -> dict[str, Any]:
    settings = get_settings()
    ensure_project_dirs(settings)
    orders = _read_csv(settings.landing_dir / "orders.csv")
    payments = _read_csv(settings.landing_dir / "payments.csv")
    returns = _read_csv(settings.landing_dir / "returns.csv")

    # Gross revenue intentionally reflects the unreliable pre-cleaning report:
    # duplicates, cancelled orders, failed-payment orders, and returned orders are included.
    gross_revenue = sum(max(_money(row.get("order_total")), 0) for row in orders)

    successful_payment_orders = {
        (row.get("order_id") or "").strip()
        for row in payments
        if normalize(row.get("payment_status")) in {"paid", "authorized", "refunded"}
    }
    refund_by_order: defaultdict[str, float] = defaultdict(float)
    for row in returns:
        refund_by_order[(row.get("order_id") or "").strip()] += max(_money(row.get("refund_amount")), 0)

    seen_orders: set[str] = set()
    corrected_net_revenue = 0.0
    cancelled_order_revenue = 0.0
    failed_payment_revenue = 0.0
    returned_revenue = sum(refund_by_order.values())
    campaign_revenue: defaultdict[str, float] = defaultdict(float)

    for row in orders:
        order_id = (row.get("order_id") or "").strip()
        if not order_id or order_id in seen_orders:
            continue
        seen_orders.add(order_id)
        amount = max(_money(row.get("order_total")), 0)
        status = normalize(row.get("order_status"))
        if status == "cancelled":
            cancelled_order_revenue += amount
            continue
        if order_id not in successful_payment_orders or status == "failed_payment":
            failed_payment_revenue += amount
            continue
        net_amount = max(amount - refund_by_order.get(order_id, 0), 0)
        corrected_net_revenue += net_amount
        campaign_revenue[row.get("campaign_id") or "unattributed"] += net_amount

    revenue_overstatement = max(gross_revenue - corrected_net_revenue, 0)
    metrics = {
        "gross_revenue": round(gross_revenue, 2),
        "corrected_net_revenue": round(corrected_net_revenue, 2),
        "revenue_overstatement_amount": round(revenue_overstatement, 2),
        "revenue_overstatement_percentage": _pct(revenue_overstatement, gross_revenue),
        "returned_revenue": round(returned_revenue, 2),
        "cancelled_order_revenue": round(cancelled_order_revenue, 2),
        "failed_payment_revenue": round(failed_payment_revenue, 2),
        "campaign_corrected_revenue": {
            key: round(value, 2)
            for key, value in sorted(campaign_revenue.items(), key=lambda item: item[1], reverse=True)[:15]
        },
    }

    report = [
        "# Business Impact Report",
        "",
        f"Pipeline run: `{settings.pipeline_run_id}`",
        "",
        "This portfolio project uses honest language: the platform identifies reporting overstatement and improves KPI accuracy. It does not claim real company revenue impact.",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Gross revenue from unreliable raw-style logic | ${metrics['gross_revenue']:,.2f} |",
        f"| Corrected net revenue | ${metrics['corrected_net_revenue']:,.2f} |",
        f"| Identified revenue overstatement | ${metrics['revenue_overstatement_amount']:,.2f} |",
        f"| Revenue overstatement percentage | {metrics['revenue_overstatement_percentage']}% |",
        f"| Returned revenue/refunds | ${metrics['returned_revenue']:,.2f} |",
        f"| Cancelled order revenue excluded | ${metrics['cancelled_order_revenue']:,.2f} |",
        f"| Failed-payment revenue excluded | ${metrics['failed_payment_revenue']:,.2f} |",
        "",
        "## Campaign-Level Corrected Revenue",
        "",
        "| Campaign | Corrected revenue |",
        "|---|---:|",
    ]
    for campaign, revenue in metrics["campaign_corrected_revenue"].items():
        report.append(f"| {campaign or 'unattributed'} | ${revenue:,.2f} |")

    (settings.reports_dir / "business_impact_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    (settings.archive_dir / "business_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    logger.info("Wrote business impact report")
    return metrics


def main() -> None:
    calculate_business_metrics()


if __name__ == "__main__":
    main()
