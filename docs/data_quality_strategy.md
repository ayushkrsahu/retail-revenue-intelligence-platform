# Data Quality Strategy

The project intentionally generates messy retail data to show how a data platform can improve reporting trust.

## Generated Issues

- Duplicate orders and duplicate customers
- Missing customer IDs
- Inconsistent email casing and whitespace
- Inconsistent date formats
- Invalid prices and quantities
- Invalid payment statuses and failed payments
- Returned and cancelled orders
- Inventory mismatches
- Orphan foreign keys
- Web events without matching orders
- Duplicate payment records
- Returns without matching sales

## Validation Rules

Python validation checks required columns, missing IDs, invalid statuses, invalid numeric fields, bad dates, duplicate business keys, and inventory mismatches. Rejected rows are written with raw payloads and reasons.

## dbt Tests

dbt tests enforce:

- `not_null`
- `unique`
- `relationships`
- `accepted_values`
- No negative corrected revenue
- No duplicate cleaned order items
- Valid net revenue logic
- No invalid payment statuses after staging

## Audit Tables

The audit schema records pipeline runs, source file manifests, quality results, rejected records, and row count reconciliation. This makes the portfolio project explainable in operational terms.
