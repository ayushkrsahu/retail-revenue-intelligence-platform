select
    orders.order_id,
    orders.customer_id,
    orders.order_date,
    orders.order_status,
    orders.channel,
    orders.campaign_id,
    orders.currency,
    orders.order_total,
    orders.order_status not in ('cancelled', 'failed_payment') as revenue_eligible_status_flag,
    orders.source_file_name,
    orders.batch_id,
    orders.pipeline_run_id,
    orders.loaded_at
from {{ ref('stg_orders') }} orders
where exists (
    select 1
    from {{ ref('stg_customers') }} customers
    where customers.customer_id = orders.customer_id
)
