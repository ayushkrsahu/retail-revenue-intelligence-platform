select
    {{ generate_surrogate_key(['event_id']) }} as fact_web_event_key,
    event_id,
    case when customer_id is not null then {{ generate_surrogate_key(['customer_id']) }} end as customer_key,
    order_id,
    {{ generate_surrogate_key(["coalesce(campaign_id, 'unattributed')"]) }} as campaign_key,
    to_char(event_date, 'YYYYMMDD')::integer as date_key,
    event_type,
    device_type,
    pipeline_run_id,
    loaded_at
from {{ ref('stg_web_events') }}
