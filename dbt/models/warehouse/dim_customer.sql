select
    {{ generate_surrogate_key(['customer_id']) }} as customer_key,
    customer_id,
    resolved_customer_id,
    identity_key,
    email,
    first_name,
    last_name,
    customer_status,
    matched_customer_count,
    pipeline_run_id,
    loaded_at
from {{ ref('int_customer_identity_resolution') }}
