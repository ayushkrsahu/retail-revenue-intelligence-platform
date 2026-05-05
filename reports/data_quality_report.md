# Data Quality Report

Pipeline run: `manual__2026-05-05T07_10_21.146500+00_00`

| Metric | Before cleaning | After cleaning |
|---|---:|---:|
| Duplicate order rate | 1.79% | 0.0% |
| Missing customer ID rate | 3.64% | 0.0% |
| Invalid payment status rate | 1.66% | 0.0% |
| Invalid price/quantity rate | 3.6% | 0.0% |

After-cleaning source: dbt staging models.

- Total processed rows: 79,616
- Total rejected-record candidates: 2,705
- Clean record percentage: 96.6%
- Pipeline runtime: 2.23 seconds

## Rejected Rows By Reason

| Rejection reason | Count |
|---|---:|
| duplicate_customer | 67 |
| duplicate_order | 182 |
| duplicate_payment | 122 |
| invalid_base_price | 8 |
| invalid_order_total | 235 |
| invalid_payment_status | 168 |
| invalid_quantity | 368 |
| invalid_refund_amount | 17 |
| invalid_unit_price | 668 |
| missing_customer_id | 371 |
| missing_product_id | 169 |
| reserved_exceeds_on_hand | 364 |
