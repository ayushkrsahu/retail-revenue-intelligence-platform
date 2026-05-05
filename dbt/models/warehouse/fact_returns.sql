select
    {{ generate_surrogate_key(['return_id']) }} as fact_return_key,
    return_id,
    order_id,
    {{ generate_surrogate_key(['product_id']) }} as product_key,
    to_char(return_date, 'YYYYMMDD')::integer as date_key,
    return_quantity,
    refund_amount,
    return_reason,
    pipeline_run_id,
    loaded_at
from {{ ref('int_valid_returns') }}
