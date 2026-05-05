with cleaned as (
    select
        nullif(trim(customer_id), '') as customer_id,
        initcap(trim(first_name)) as first_name,
        initcap(trim(last_name)) as last_name,
        case
            when lower(trim(email)) like '%@%.%' then lower(trim(email))
            else null
        end as email,
        nullif(trim(phone), '') as phone,
        lower(nullif(trim(status), '')) as customer_status,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (
            partition by lower(trim(customer_id))
            order by loaded_at desc
        ) as row_rank
    from {{ source('raw', 'customers') }}
    where nullif(trim(customer_id), '') is not null
)
select
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    coalesce(nullif(customer_status, ''), 'unknown') as customer_status,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
