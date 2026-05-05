select
    {{ generate_surrogate_key(['location_id']) }} as customer_location_key,
    location_id,
    customer_id,
    country,
    state,
    city,
    postal_code,
    effective_from,
    pipeline_run_id,
    loaded_at
from {{ ref('stg_customer_locations') }}
