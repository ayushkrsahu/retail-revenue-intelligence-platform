with cleaned as (
    select
        nullif(trim(order_id), '') as order_id,
        nullif(trim(customer_id), '') as customer_id,
        case
            when trim(order_date) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(order_date), 'YYYY-MM-DD')
            when trim(order_date) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(order_date), 'MM/DD/YYYY')
            when trim(order_date) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(order_date), 'YYYY/MM/DD')
            when trim(order_date) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(order_date), 'DD-MM-YYYY')
            when trim(order_date) ~ '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$' then to_timestamp(trim(order_date), 'YYYY-MM-DD HH24:MI:SS')::date
            else null
        end as order_date,
        lower(trim(order_status)) as order_status,
        case
            when lower(trim(channel)) in ('web', 'mobile_app', 'store', 'marketplace') then lower(trim(channel))
            when lower(trim(channel)) = 'store' then 'store'
            else 'unknown'
        end as channel,
        nullif(trim(campaign_id), '') as campaign_id,
        upper(trim(currency)) as currency,
        case when trim(order_total) ~ '^-?[0-9]+(\.[0-9]+)?$' then trim(order_total)::numeric(18, 2) end as order_total,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(order_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'orders') }}
    where nullif(trim(order_id), '') is not null
)
select
    order_id,
    customer_id,
    order_date,
    order_status,
    channel,
    campaign_id,
    currency,
    order_total,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and customer_id is not null
  and order_date is not null
  and order_status in ('completed', 'cancelled', 'returned', 'pending', 'failed_payment')
  and order_total > 0
