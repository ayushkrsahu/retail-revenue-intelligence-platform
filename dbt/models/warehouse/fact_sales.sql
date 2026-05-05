with item_totals as (
    select
        order_id,
        sum(gross_item_revenue) as total_item_revenue
    from {{ ref('stg_order_items') }}
    group by 1
),
sales as (
    select
        items.order_item_id,
        items.order_id,
        revenue.customer_id,
        items.product_id,
        revenue.order_date,
        revenue.channel,
        coalesce(revenue.campaign_id, 'unattributed') as campaign_id,
        revenue.order_status,
        items.quantity,
        items.unit_price,
        items.discount_amount,
        items.gross_item_revenue,
        revenue.gross_revenue as order_gross_revenue,
        revenue.corrected_net_revenue as order_corrected_net_revenue,
        revenue.revenue_overstatement_amount,
        case
            when totals.total_item_revenue > 0
                then round(items.gross_item_revenue / totals.total_item_revenue * revenue.corrected_net_revenue, 2)
            else 0
        end as corrected_net_revenue,
        revenue.primary_adjustment_reason,
        items.pipeline_run_id,
        items.loaded_at
    from {{ ref('stg_order_items') }} items
    join {{ ref('int_revenue_adjustments') }} revenue using (order_id)
    join item_totals totals using (order_id)
)
select
    {{ generate_surrogate_key(['order_item_id']) }} as fact_sales_key,
    order_item_id,
    order_id,
    {{ generate_surrogate_key(['customer_id']) }} as customer_key,
    {{ generate_surrogate_key(['product_id']) }} as product_key,
    to_char(order_date, 'YYYYMMDD')::integer as date_key,
    {{ generate_surrogate_key(['campaign_id']) }} as campaign_key,
    {{ generate_surrogate_key(['channel']) }} as channel_key,
    order_status,
    quantity,
    unit_price,
    discount_amount,
    gross_item_revenue,
    order_gross_revenue,
    order_corrected_net_revenue,
    corrected_net_revenue,
    revenue_overstatement_amount,
    primary_adjustment_reason,
    pipeline_run_id,
    loaded_at
from sales
