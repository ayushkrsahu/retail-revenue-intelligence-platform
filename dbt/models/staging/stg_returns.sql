with cleaned as (
    select
        nullif(trim(return_id), '') as return_id,
        nullif(trim(order_id), '') as order_id,
        nullif(trim(product_id), '') as product_id,
        case when trim(return_quantity) ~ '^-?[0-9]+$' then trim(return_quantity)::integer end as return_quantity,
        case when trim(refund_amount) ~ '^-?[0-9]+(\.[0-9]+)?$' then trim(refund_amount)::numeric(18, 2) end as refund_amount,
        lower(nullif(trim(return_reason), '')) as return_reason,
        case
            when trim(return_date) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(return_date), 'YYYY-MM-DD')
            when trim(return_date) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(return_date), 'MM/DD/YYYY')
            when trim(return_date) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(return_date), 'YYYY/MM/DD')
            when trim(return_date) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(return_date), 'DD-MM-YYYY')
            else null
        end as return_date,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(return_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'returns') }}
    where nullif(trim(return_id), '') is not null
)
select
    return_id,
    order_id,
    product_id,
    return_quantity,
    refund_amount,
    coalesce(return_reason, 'unknown') as return_reason,
    return_date,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and order_id is not null
  and product_id is not null
  and return_quantity > 0
  and refund_amount > 0
  and return_date is not null
