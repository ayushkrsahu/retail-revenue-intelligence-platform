select
    returns.return_id,
    returns.order_id,
    returns.product_id,
    returns.return_quantity,
    returns.refund_amount,
    returns.return_reason,
    returns.return_date,
    returns.source_file_name,
    returns.batch_id,
    returns.pipeline_run_id,
    returns.loaded_at
from {{ ref('stg_returns') }} returns
where exists (
    select 1
    from {{ ref('int_valid_orders') }} orders
    where orders.order_id = returns.order_id
)
