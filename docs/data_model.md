# Data Model

The warehouse layer uses a snowflake schema. Fact tables store measurable business events, while dimensions store descriptive context. Some dimensions are normalized into related dimensions to demonstrate warehouse design beyond a flat star schema.

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_SALES : customer_key
    DIM_PRODUCT ||--o{ FACT_SALES : product_key
    DIM_PRODUCT_CATEGORY ||--o{ DIM_PRODUCT : product_category_key
    DIM_SUPPLIER ||--o{ DIM_PRODUCT : supplier_key
    DIM_DATE ||--o{ FACT_SALES : date_key
    DIM_CAMPAIGN ||--o{ FACT_SALES : campaign_key
    DIM_CHANNEL ||--o{ FACT_SALES : channel_key
    DIM_PAYMENT_METHOD ||--o{ FACT_PAYMENTS : payment_method_key
    DIM_PRODUCT ||--o{ FACT_RETURNS : product_key
    DIM_PRODUCT ||--o{ FACT_INVENTORY_SNAPSHOT : product_key
```

## Facts

- `warehouse.fact_sales`: order-item sales with corrected net revenue allocation
- `warehouse.fact_payments`: payment attempts and payment status outcomes
- `warehouse.fact_returns`: product returns and refund amounts
- `warehouse.fact_inventory_snapshot`: stock availability and mismatch flags
- `warehouse.fact_web_events`: clickstream and conversion events

## Dimensions

- `warehouse.dim_customer`
- `warehouse.dim_customer_location`
- `warehouse.dim_product`
- `warehouse.dim_product_category`
- `warehouse.dim_supplier`
- `warehouse.dim_date`
- `warehouse.dim_payment_method`
- `warehouse.dim_campaign`
- `warehouse.dim_channel`

## Surrogate Keys

dbt uses a macro to generate deterministic hash surrogate keys from natural keys. This keeps facts stable even when raw source IDs have inconsistent casing or whitespace.

## Marts

Marts are modeled around business questions: daily revenue, product performance, customer lifetime value, campaign ROI, payment failures, return rates, inventory stockout risk, and executive KPIs.
