with sales as (
    select
        product_key,
        count(distinct order_id) as order_count,
        sum(quantity) as units_sold,
        sum(corrected_net_revenue) as corrected_net_revenue
    from {{ ref('fact_sales') }}
    group by 1
),
returns as (
    select
        product_key,
        count(*) as return_count,
        sum(return_quantity) as returned_units,
        sum(refund_amount) as refund_amount
    from {{ ref('fact_returns') }}
    group by 1
)
select
    products.product_id,
    products.product_name,
    coalesce(sales.order_count, 0) as order_count,
    coalesce(sales.units_sold, 0) as units_sold,
    coalesce(returns.return_count, 0) as return_count,
    coalesce(returns.returned_units, 0) as returned_units,
    coalesce(returns.refund_amount, 0)::numeric(18, 2) as refund_amount,
    round(coalesce(returns.returned_units, 0)::numeric / nullif(sales.units_sold, 0) * 100, 2) as unit_return_rate_percentage
from {{ ref('dim_product') }} products
left join sales using (product_key)
left join returns using (product_key)
