with sales as (
    select
        product_key,
        count(distinct order_id) as order_count,
        sum(quantity) as units_sold,
        sum(gross_item_revenue) as gross_revenue,
        sum(corrected_net_revenue) as corrected_net_revenue
    from {{ ref('fact_sales') }}
    group by 1
),
returns as (
    select
        product_key,
        count(*) as return_count,
        sum(refund_amount) as refund_amount
    from {{ ref('fact_returns') }}
    group by 1
)
select
    products.product_id,
    products.product_name,
    categories.category_name,
    suppliers.supplier_name,
    coalesce(sales.order_count, 0) as order_count,
    coalesce(sales.units_sold, 0) as units_sold,
    coalesce(sales.gross_revenue, 0)::numeric(18, 2) as gross_revenue,
    coalesce(sales.corrected_net_revenue, 0)::numeric(18, 2) as corrected_net_revenue,
    coalesce(returns.return_count, 0) as return_count,
    coalesce(returns.refund_amount, 0)::numeric(18, 2) as refund_amount
from {{ ref('dim_product') }} products
left join sales using (product_key)
left join returns using (product_key)
left join {{ ref('dim_product_category') }} categories using (product_category_key)
left join {{ ref('dim_supplier') }} suppliers using (supplier_key)
