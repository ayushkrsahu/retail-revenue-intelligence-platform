with cleaned as (
    select
        nullif(trim(event_id), '') as event_id,
        nullif(trim(customer_id), '') as customer_id,
        nullif(trim(order_id), '') as order_id,
        nullif(trim(campaign_id), '') as campaign_id,
        lower(trim(event_type)) as event_type,
        case
            when trim(event_ts) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(event_ts), 'YYYY-MM-DD')
            when trim(event_ts) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(event_ts), 'MM/DD/YYYY')
            when trim(event_ts) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(event_ts), 'YYYY/MM/DD')
            when trim(event_ts) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(event_ts), 'DD-MM-YYYY')
            when trim(event_ts) ~ '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$' then to_timestamp(trim(event_ts), 'YYYY-MM-DD HH24:MI:SS')::date
            else null
        end as event_date,
        lower(trim(device_type)) as device_type,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(event_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'web_events') }}
    where nullif(trim(event_id), '') is not null
)
select
    event_id,
    customer_id,
    order_id,
    campaign_id,
    event_type,
    event_date,
    case when device_type in ('desktop', 'mobile', 'tablet') then device_type else 'unknown' end as device_type,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and event_type in ('page_view', 'product_view', 'add_to_cart', 'checkout_start', 'purchase')
  and event_date is not null
