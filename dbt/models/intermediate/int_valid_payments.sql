select
    payment_id,
    order_id,
    payment_method,
    payment_status,
    paid_amount,
    payment_date,
    payment_status in ('paid', 'authorized', 'refunded') as successful_payment_flag,
    payment_status in ('failed', 'chargeback') as failed_payment_flag,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from {{ ref('stg_payments') }}
where order_id is not null
