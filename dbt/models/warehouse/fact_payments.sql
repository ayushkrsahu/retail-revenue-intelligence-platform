select
    {{ generate_surrogate_key(['payment_id']) }} as fact_payment_key,
    payment_id,
    order_id,
    {{ generate_surrogate_key(['payment_method']) }} as payment_method_key,
    to_char(payment_date, 'YYYYMMDD')::integer as date_key,
    payment_status,
    paid_amount,
    successful_payment_flag,
    failed_payment_flag,
    pipeline_run_id,
    loaded_at
from {{ ref('int_valid_payments') }}
