from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import Any


VALID_ORDER_STATUSES = {"completed", "cancelled", "returned", "pending", "failed_payment"}
VALID_PAYMENT_STATUSES = {"paid", "failed", "refunded", "authorized", "chargeback"}


def clean_text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def normalize(value: Any) -> str:
    return clean_text(value).lower()


def is_positive_number(value: Any) -> bool:
    try:
        return float(clean_text(value)) > 0
    except ValueError:
        return False


def is_positive_int(value: Any) -> bool:
    try:
        return int(float(clean_text(value))) > 0
    except ValueError:
        return False


def parse_date(value: Any) -> datetime | None:
    raw = clean_text(value)
    if not raw:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def row_identifier(table_name: str, row: dict[str, Any]) -> str:
    candidates = {
        "customers": "customer_id",
        "customer_locations": "location_id",
        "products": "product_id",
        "product_categories": "category_id",
        "suppliers": "supplier_id",
        "orders": "order_id",
        "order_items": "order_item_id",
        "payments": "payment_id",
        "returns": "return_id",
        "inventory_snapshots": "snapshot_id",
        "marketing_campaigns": "campaign_id",
        "web_events": "event_id",
    }
    key = candidates.get(table_name)
    return clean_text(row.get(key, "")) if key else ""


def rejection_reasons(table_name: str, row: dict[str, Any]) -> list[str]:
    """Return validation failures for the row without mutating source data."""
    reasons: list[str] = []

    if table_name == "orders":
        if not clean_text(row.get("order_id")):
            reasons.append("missing_order_id")
        if not clean_text(row.get("customer_id")):
            reasons.append("missing_customer_id")
        if normalize(row.get("order_status")) not in VALID_ORDER_STATUSES:
            reasons.append("invalid_order_status")
        if not is_positive_number(row.get("order_total")):
            reasons.append("invalid_order_total")
        if not parse_date(row.get("order_date")):
            reasons.append("invalid_order_date")

    elif table_name == "order_items":
        if not clean_text(row.get("order_item_id")):
            reasons.append("missing_order_item_id")
        if not clean_text(row.get("order_id")):
            reasons.append("missing_order_id")
        if not clean_text(row.get("product_id")):
            reasons.append("missing_product_id")
        if not is_positive_int(row.get("quantity")):
            reasons.append("invalid_quantity")
        if not is_positive_number(row.get("unit_price")):
            reasons.append("invalid_unit_price")

    elif table_name == "payments":
        if not clean_text(row.get("payment_id")):
            reasons.append("missing_payment_id")
        if not clean_text(row.get("order_id")):
            reasons.append("missing_order_id")
        if normalize(row.get("payment_status")) not in VALID_PAYMENT_STATUSES:
            reasons.append("invalid_payment_status")
        if not parse_date(row.get("payment_date")):
            reasons.append("invalid_payment_date")

    elif table_name == "returns":
        if not clean_text(row.get("return_id")):
            reasons.append("missing_return_id")
        if not clean_text(row.get("order_id")):
            reasons.append("missing_order_id")
        if not is_positive_int(row.get("return_quantity")):
            reasons.append("invalid_return_quantity")
        if not is_positive_number(row.get("refund_amount")):
            reasons.append("invalid_refund_amount")

    elif table_name == "products":
        if not clean_text(row.get("product_id")):
            reasons.append("missing_product_id")
        if not is_positive_number(row.get("base_price")):
            reasons.append("invalid_base_price")

    elif table_name == "inventory_snapshots":
        if not clean_text(row.get("snapshot_id")):
            reasons.append("missing_snapshot_id")
        if not clean_text(row.get("product_id")):
            reasons.append("missing_product_id")
        try:
            on_hand = int(float(clean_text(row.get("quantity_on_hand"))))
            reserved = int(float(clean_text(row.get("reserved_quantity"))))
            if on_hand < 0 or reserved < 0:
                reasons.append("negative_inventory")
            if reserved > on_hand:
                reasons.append("reserved_exceeds_on_hand")
        except ValueError:
            reasons.append("invalid_inventory_quantity")

    elif table_name == "web_events":
        if not clean_text(row.get("event_id")):
            reasons.append("missing_event_id")
        if normalize(row.get("event_type")) not in {"page_view", "product_view", "add_to_cart", "checkout_start", "purchase"}:
            reasons.append("invalid_event_type")

    return reasons


def count_reasons(rejections: list[dict[str, str]]) -> Counter[str]:
    counter: Counter[str] = Counter()
    for row in rejections:
        for reason in row["rejection_reason"].split("|"):
            counter[reason] += 1
    return counter
