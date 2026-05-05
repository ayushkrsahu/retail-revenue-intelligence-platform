with cleaned as (
    select
        nullif(trim(payment_id), '') as payment_id,
        nullif(trim(order_id), '') as order_id,
        case
            when lower(trim(payment_method)) in ('card', 'wallet', 'bank_transfer', 'gift_card', 'cod') then lower(trim(payment_method))
            else 'other'
        end as payment_method,
        lower(trim(payment_status)) as payment_status,
        case when trim(paid_amount) ~ '^-?[0-9]+(\.[0-9]+)?$' then greatest(trim(paid_amount)::numeric(18, 2), 0) else 0 end as paid_amount,
        case
            when trim(payment_date) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(payment_date), 'YYYY-MM-DD')
            when trim(payment_date) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(payment_date), 'MM/DD/YYYY')
            when trim(payment_date) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(payment_date), 'YYYY/MM/DD')
            when trim(payment_date) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(payment_date), 'DD-MM-YYYY')
            when trim(payment_date) ~ '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$' then to_timestamp(trim(payment_date), 'YYYY-MM-DD HH24:MI:SS')::date
            else null
        end as payment_date,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(payment_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'payments') }}
    where nullif(trim(payment_id), '') is not null
)
select
    payment_id,
    order_id,
    payment_method,
    payment_status,
    paid_amount,
    payment_date,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and order_id is not null
  and payment_status in ('paid', 'failed', 'refunded', 'authorized', 'chargeback')
  and payment_date is not null
