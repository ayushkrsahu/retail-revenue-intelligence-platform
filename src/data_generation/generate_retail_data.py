from __future__ import annotations

import argparse
import csv
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from src.utils.config import ensure_project_dirs, get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class ScaleConfig:
    orders: int
    avg_items_per_order: int
    customers: int
    products: int
    campaigns: int
    suppliers: int


SCALE_CONFIGS = {
    "small": ScaleConfig(orders=10_000, avg_items_per_order=3, customers=3_000, products=750, campaigns=24, suppliers=80),
    "medium": ScaleConfig(orders=250_000, avg_items_per_order=4, customers=60_000, products=5_000, campaigns=80, suppliers=400),
    "large": ScaleConfig(orders=2_000_000, avg_items_per_order=5, customers=450_000, products=25_000, campaigns=200, suppliers=1_200),
}

CATEGORY_NAMES = [
    ("CAT-001", "Electronics", ""),
    ("CAT-002", "Home", ""),
    ("CAT-003", "Grocery", ""),
    ("CAT-004", "Fashion", ""),
    ("CAT-005", "Beauty", ""),
    ("CAT-006", "Sports", ""),
    ("CAT-101", "Mobile Phones", "CAT-001"),
    ("CAT-102", "Laptops", "CAT-001"),
    ("CAT-201", "Kitchen", "CAT-002"),
    ("CAT-301", "Pantry", "CAT-003"),
    ("CAT-401", "Shoes", "CAT-004"),
    ("CAT-501", "Skin Care", "CAT-005"),
]

FIRST_NAMES = ["Ava", "Liam", "Mia", "Noah", "Isha", "Arjun", "Sara", "Ethan", "Zoe", "Kabir"]
LAST_NAMES = ["Shah", "Smith", "Patel", "Jones", "Garcia", "Mehta", "Brown", "Khan", "Davis", "Roy"]
CHANNELS = ["web", "store", "mobile_app", "marketplace"]
PAYMENT_METHODS = ["card", "wallet", "bank_transfer", "gift_card", "cod"]
VALID_PAYMENT_STATUSES = ["paid", "failed", "refunded", "authorized", "chargeback"]
ORDER_STATUSES = ["completed", "cancelled", "returned", "pending", "failed_payment"]
EVENT_TYPES = ["page_view", "product_view", "add_to_cart", "checkout_start", "purchase"]


def _write_csv(path: Path, fieldnames: list[str], rows) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    logger.info("Wrote %s rows to %s", count, path)
    return count


def _weird_date(dt: datetime, rng: random.Random) -> str:
    formats = ["%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y", "%Y-%m-%d %H:%M:%S"]
    return dt.strftime(rng.choice(formats))


def _money(value: float) -> str:
    return f"{value:.2f}"


def generate_retail_data(
    scale: str = "small",
    output_dir: Path | None = None,
    seed: int = 42,
    orders_override: int | None = None,
) -> dict[str, int]:
    """Generate deterministic messy retail data into the landing zone."""
    if scale not in SCALE_CONFIGS:
        raise ValueError(f"Unknown scale {scale!r}. Use one of {sorted(SCALE_CONFIGS)}")

    settings = get_settings()
    ensure_project_dirs(settings)
    output_dir = output_dir or settings.landing_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    cfg = SCALE_CONFIGS[scale]
    order_count = orders_override or cfg.orders
    rng = random.Random(seed)
    start_date = datetime(2025, 1, 1)

    generated: dict[str, int] = {}

    category_rows = [
        {
            "category_id": cat_id,
            "category_name": name if rng.random() > 0.15 else f" {name.upper()} ",
            "parent_category_id": parent,
        }
        for cat_id, name, parent in CATEGORY_NAMES
    ]
    generated["product_categories"] = _write_csv(
        output_dir / "product_categories.csv",
        ["category_id", "category_name", "parent_category_id"],
        category_rows,
    )

    supplier_rows = []
    for idx in range(1, cfg.suppliers + 1):
        supplier_rows.append(
            {
                "supplier_id": f"SUP-{idx:05d}",
                "supplier_name": f"{rng.choice(['North', 'Prime', 'Metro', 'Global'])} Supplier {idx}",
                "country": rng.choice(["US", "USA", "United States", "IN", "GB", "CA"]),
                "rating": rng.choice(["A", "B", "C", ""]),
            }
        )
    generated["suppliers"] = _write_csv(
        output_dir / "suppliers.csv",
        ["supplier_id", "supplier_name", "country", "rating"],
        supplier_rows,
    )

    product_rows = []
    for idx in range(1, cfg.products + 1):
        base_price = round(rng.uniform(5, 500), 2)
        if rng.random() < 0.01:
            base_price = rng.choice([-10.0, 0.0])
        product_rows.append(
            {
                "product_id": f"PROD-{idx:06d}",
                "product_name": f"{rng.choice(['Essential', 'Premium', 'Value', 'Urban'])} Item {idx}",
                "category_id": rng.choice(category_rows)["category_id"] if rng.random() > 0.01 else "CAT-999",
                "supplier_id": f"SUP-{rng.randint(1, cfg.suppliers):05d}" if rng.random() > 0.01 else "SUP-99999",
                "base_price": _money(base_price),
                "active_flag": rng.choice(["true", "false", "TRUE", " yes ", ""]),
            }
        )
    generated["products"] = _write_csv(
        output_dir / "products.csv",
        ["product_id", "product_name", "category_id", "supplier_id", "base_price", "active_flag"],
        product_rows,
    )

    customer_rows = []
    location_rows = []
    for idx in range(1, cfg.customers + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        email = f"{first}.{last}{idx}@example.com"
        if rng.random() < 0.08:
            email = rng.choice([email.upper(), f" {email} ", email.replace("@", " at ")])
        customer_id = f"CUST-{idx:07d}"
        customer_rows.append(
            {
                "customer_id": customer_id,
                "first_name": first,
                "last_name": last,
                "email": email,
                "phone": f"+1-555-{rng.randint(1000, 9999)}",
                "created_at": _weird_date(start_date - timedelta(days=rng.randint(0, 900)), rng),
                "status": rng.choice(["active", "ACTIVE", "inactive", " blocked ", ""]),
            }
        )
        if rng.random() < 0.02:
            duplicate = dict(customer_rows[-1])
            duplicate["email"] = duplicate["email"].upper()
            customer_rows.append(duplicate)
        location_rows.append(
            {
                "location_id": f"LOC-{idx:07d}",
                "customer_id": customer_id if rng.random() > 0.01 else "CUST-9999999",
                "country": rng.choice(["US", "USA", "United States"]),
                "state": rng.choice(["CA", "NY", "TX", "WA", "IL"]),
                "city": rng.choice(["San Francisco", "New York", "Austin", "Seattle", "Chicago"]),
                "postal_code": str(rng.randint(10000, 99999)),
                "effective_from": _weird_date(start_date - timedelta(days=rng.randint(0, 800)), rng),
            }
        )
    generated["customers"] = _write_csv(
        output_dir / "customers.csv",
        ["customer_id", "first_name", "last_name", "email", "phone", "created_at", "status"],
        customer_rows,
    )
    generated["customer_locations"] = _write_csv(
        output_dir / "customer_locations.csv",
        ["location_id", "customer_id", "country", "state", "city", "postal_code", "effective_from"],
        location_rows,
    )

    campaign_rows = []
    for idx in range(1, cfg.campaigns + 1):
        campaign_start = start_date + timedelta(days=rng.randint(0, 280))
        campaign_rows.append(
            {
                "campaign_id": f"CAMP-{idx:05d}",
                "campaign_name": f"{rng.choice(['Spring', 'Back to School', 'Holiday', 'Loyalty'])} Campaign {idx}",
                "channel": rng.choice(CHANNELS + ["Email", " social "]),
                "start_date": _weird_date(campaign_start, rng),
                "end_date": _weird_date(campaign_start + timedelta(days=rng.randint(10, 60)), rng),
                "spend_amount": _money(rng.uniform(1_000, 50_000)),
            }
        )
    generated["marketing_campaigns"] = _write_csv(
        output_dir / "marketing_campaigns.csv",
        ["campaign_id", "campaign_name", "channel", "start_date", "end_date", "spend_amount"],
        campaign_rows,
    )

    counts = _write_transactional_files(output_dir, cfg, order_count, product_rows, rng, start_date)
    generated.update(counts)
    generated["inventory_snapshots"] = _write_inventory(output_dir, cfg, product_rows, rng, start_date)
    return generated


def _write_transactional_files(
    output_dir: Path,
    cfg: ScaleConfig,
    order_count: int,
    product_rows: list[dict[str, str]],
    rng: random.Random,
    start_date: datetime,
) -> dict[str, int]:
    order_fields = ["order_id", "customer_id", "order_date", "order_status", "channel", "campaign_id", "currency", "order_total"]
    item_fields = ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "discount_amount"]
    payment_fields = ["payment_id", "order_id", "payment_method", "payment_status", "paid_amount", "payment_date"]
    return_fields = ["return_id", "order_id", "product_id", "return_quantity", "refund_amount", "return_reason", "return_date"]
    web_fields = ["event_id", "customer_id", "order_id", "campaign_id", "event_type", "event_ts", "device_type"]

    counts = {name: 0 for name in ["orders", "order_items", "payments", "returns", "web_events"]}
    with (
        (output_dir / "orders.csv").open("w", newline="", encoding="utf-8") as orders_f,
        (output_dir / "order_items.csv").open("w", newline="", encoding="utf-8") as items_f,
        (output_dir / "payments.csv").open("w", newline="", encoding="utf-8") as payments_f,
        (output_dir / "returns.csv").open("w", newline="", encoding="utf-8") as returns_f,
        (output_dir / "web_events.csv").open("w", newline="", encoding="utf-8") as web_f,
    ):
        order_writer = csv.DictWriter(orders_f, fieldnames=order_fields)
        item_writer = csv.DictWriter(items_f, fieldnames=item_fields)
        payment_writer = csv.DictWriter(payments_f, fieldnames=payment_fields)
        return_writer = csv.DictWriter(returns_f, fieldnames=return_fields)
        web_writer = csv.DictWriter(web_f, fieldnames=web_fields)
        for writer in [order_writer, item_writer, payment_writer, return_writer, web_writer]:
            writer.writeheader()

        item_id = 1
        return_id = 1
        event_id = 1
        for order_idx in range(1, order_count + 1):
            order_id = f"ORD-{order_idx:09d}"
            customer_id = f"CUST-{rng.randint(1, cfg.customers):07d}"
            if rng.random() < 0.035:
                customer_id = ""
            elif rng.random() < 0.01:
                customer_id = "CUST-9999999"

            order_date = start_date + timedelta(days=rng.randint(0, 364), minutes=rng.randint(0, 1_439))
            status = rng.choices(
                ORDER_STATUSES,
                weights=[0.76, 0.07, 0.06, 0.05, 0.06],
                k=1,
            )[0]
            campaign_id = f"CAMP-{rng.randint(1, cfg.campaigns):05d}" if rng.random() > 0.2 else ""

            item_total = 0.0
            order_products = []
            item_count = max(1, int(rng.expovariate(1 / cfg.avg_items_per_order)))
            for _ in range(item_count):
                product = rng.choice(product_rows)
                product_id = product["product_id"]
                if rng.random() < 0.006:
                    product_id = ""
                quantity = rng.randint(1, 4)
                if rng.random() < 0.012:
                    quantity = rng.choice([-2, -1, 0])
                price = float(product["base_price"] or 0)
                if rng.random() < 0.012:
                    price = rng.choice([-25.0, 0.0])
                discount = round(price * quantity * rng.choice([0, 0.05, 0.1, 0.15]), 2)
                item_total += max(quantity, 0) * max(price, 0) - discount
                order_products.append((product_id, quantity, price, discount))
                item_writer.writerow(
                    {
                        "order_item_id": f"OI-{item_id:012d}",
                        "order_id": order_id if rng.random() > 0.003 else "ORD-999999999",
                        "product_id": product_id,
                        "quantity": str(quantity),
                        "unit_price": _money(price),
                        "discount_amount": _money(discount),
                    }
                )
                counts["order_items"] += 1
                item_id += 1

            if rng.random() < 0.01:
                item_total = rng.choice([-50.0, 0.0])

            order_row = {
                "order_id": f" {order_id} " if rng.random() < 0.02 else order_id,
                "customer_id": customer_id,
                "order_date": _weird_date(order_date, rng),
                "order_status": status if rng.random() > 0.02 else status.upper(),
                "channel": rng.choice(CHANNELS + [" WEB ", "Store"]),
                "campaign_id": campaign_id,
                "currency": rng.choice(["USD", "usd", " USD "]),
                "order_total": _money(item_total),
            }
            order_writer.writerow(order_row)
            counts["orders"] += 1
            if rng.random() < 0.018:
                order_writer.writerow(order_row)
                counts["orders"] += 1

            payment_status = "paid"
            if status == "failed_payment":
                payment_status = "failed"
            elif status == "returned":
                payment_status = rng.choice(["paid", "refunded"])
            elif rng.random() < 0.035:
                payment_status = rng.choice(["failed", "chargeback", "unknown", ""])
            payment_row = {
                "payment_id": f"PAY-{order_idx:010d}",
                "order_id": order_id,
                "payment_method": rng.choice(PAYMENT_METHODS + ["CARD ", "Crypto"]),
                "payment_status": payment_status,
                "paid_amount": _money(item_total if payment_status in ["paid", "refunded", "authorized"] else 0),
                "payment_date": _weird_date(order_date + timedelta(minutes=rng.randint(1, 90)), rng),
            }
            payment_writer.writerow(payment_row)
            counts["payments"] += 1
            if rng.random() < 0.012:
                payment_writer.writerow(payment_row)
                counts["payments"] += 1

            if status == "returned" or rng.random() < 0.018:
                product_id, quantity, price, _ = rng.choice(order_products)
                return_writer.writerow(
                    {
                        "return_id": f"RET-{return_id:010d}",
                        "order_id": order_id if rng.random() > 0.015 else "ORD-888888888",
                        "product_id": product_id,
                        "return_quantity": str(max(1, abs(quantity))),
                        "refund_amount": _money(max(0, price * max(1, abs(quantity)))),
                        "return_reason": rng.choice(["damaged", "late_delivery", "wrong_size", "buyer_remorse"]),
                        "return_date": _weird_date(order_date + timedelta(days=rng.randint(1, 45)), rng),
                    }
                )
                counts["returns"] += 1
                return_id += 1

            for _ in range(rng.randint(1, 3)):
                web_writer.writerow(
                    {
                        "event_id": f"EVT-{event_id:012d}",
                        "customer_id": customer_id,
                        "order_id": order_id if rng.random() > 0.18 else "",
                        "campaign_id": campaign_id if rng.random() > 0.12 else "",
                        "event_type": rng.choice(EVENT_TYPES),
                        "event_ts": _weird_date(order_date - timedelta(minutes=rng.randint(1, 300)), rng),
                        "device_type": rng.choice(["desktop", "mobile", "tablet", "unknown"]),
                    }
                )
                counts["web_events"] += 1
                event_id += 1

    for name, count in counts.items():
        logger.info("Wrote %s rows to %s.csv", count, name)
    return counts


def _write_inventory(
    output_dir: Path,
    cfg: ScaleConfig,
    product_rows: list[dict[str, str]],
    rng: random.Random,
    start_date: datetime,
) -> int:
    fields = ["snapshot_id", "product_id", "warehouse_location", "snapshot_date", "quantity_on_hand", "reserved_quantity"]

    def rows():
        snapshot_id = 1
        for product in product_rows:
            for day_offset in [0, 7, 14, 21]:
                on_hand = rng.randint(0, 500)
                reserved = rng.randint(0, 100)
                if rng.random() < 0.012:
                    reserved = on_hand + rng.randint(1, 50)
                yield {
                    "snapshot_id": f"INV-{snapshot_id:012d}",
                    "product_id": product["product_id"] if rng.random() > 0.004 else "PROD-999999",
                    "warehouse_location": rng.choice(["west", "east", "central", "store_network"]),
                    "snapshot_date": _weird_date(start_date + timedelta(days=day_offset), rng),
                    "quantity_on_hand": str(on_hand),
                    "reserved_quantity": str(reserved),
                }
                snapshot_id += 1

    return _write_csv(output_dir / "inventory_snapshots.csv", fields, rows())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate deterministic messy retail source data.")
    parser.add_argument("--scale", choices=sorted(SCALE_CONFIGS), default="small")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--orders", type=int, default=None, help="Override order count for tests or demos.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    counts = generate_retail_data(args.scale, args.output_dir, args.seed, args.orders)
    logger.info("Generation complete: %s", counts)


if __name__ == "__main__":
    main()
