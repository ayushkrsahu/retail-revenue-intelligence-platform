# Row Count Reconciliation

Pipeline run: `manual__2026-05-05T07_10_21.146500+00_00`

| Table | Stage | Row count | Status |
|---|---|---:|---|
| all_sources | rejected | 2,705 | recorded |
| customer_locations | raw | 3,000 | matched |
| customer_locations | source | 3,000 | recorded |
| customers | raw | 3,067 | matched |
| customers | source | 3,067 | recorded |
| inventory_snapshots | raw | 3,000 | matched |
| inventory_snapshots | source | 3,000 | recorded |
| marketing_campaigns | raw | 24 | matched |
| marketing_campaigns | source | 24 | recorded |
| order_items | raw | 28,637 | matched |
| order_items | source | 28,637 | recorded |
| orders | raw | 10,182 | matched |
| orders | source | 10,182 | recorded |
| payments | raw | 10,122 | matched |
| payments | source | 10,122 | recorded |
| product_categories | raw | 12 | matched |
| product_categories | source | 12 | recorded |
| products | raw | 750 | matched |
| products | source | 750 | recorded |
| returns | raw | 779 | matched |
| returns | source | 779 | recorded |
| suppliers | raw | 80 | matched |
| suppliers | source | 80 | recorded |
| web_events | raw | 19,963 | matched |
| web_events | source | 19,963 | recorded |
| customers | staging_valid | 3,000 | recorded |
| customer_locations | staging_valid | 2,968 | recorded |
| products | staging_valid | 742 | recorded |
| product_categories | staging_valid | 12 | recorded |
| suppliers | staging_valid | 80 | recorded |
| orders | staging_valid | 9,414 | recorded |
| order_items | staging_valid | 26,115 | recorded |
| payments | staging_valid | 9,834 | recorded |
| returns | staging_valid | 599 | recorded |
| inventory_snapshots | staging_valid | 2,369 | recorded |
| marketing_campaigns | staging_valid | 9 | recorded |
| web_events | staging_valid | 19,963 | recorded |
| fact_sales | warehouse | 25,786 | recorded |
| fact_payments | warehouse | 9,834 | recorded |
| fact_returns | warehouse | 545 | recorded |
| fact_inventory_snapshot | warehouse | 2,369 | recorded |
| fact_web_events | warehouse | 19,963 | recorded |
| daily_revenue | mart | 3,408 | recorded |
| product_performance | mart | 742 | recorded |
| customer_lifetime_value | mart | 2,837 | recorded |
| campaign_roi | mart | 10 | recorded |
| payment_failure_analysis | mart | 24 | recorded |
| return_rate_analysis | mart | 742 | recorded |
| inventory_stockout_risk | mart | 1,750 | recorded |
| executive_kpi_summary | mart | 1 | recorded |
