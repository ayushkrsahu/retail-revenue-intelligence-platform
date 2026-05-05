with cleaned as (
    select
        nullif(trim(location_id), '') as location_id,
        nullif(trim(customer_id), '') as customer_id,
        case
            when upper(trim(country)) in ('US', 'USA', 'UNITED STATES') then 'US'
            else upper(trim(country))
        end as country,
        upper(trim(state)) as state,
        initcap(trim(city)) as city,
        nullif(trim(postal_code), '') as postal_code,
        case
            when trim(effective_from) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(effective_from), 'YYYY-MM-DD')
            when trim(effective_from) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(effective_from), 'MM/DD/YYYY')
            when trim(effective_from) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(effective_from), 'YYYY/MM/DD')
            when trim(effective_from) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(effective_from), 'DD-MM-YYYY')
            else null
        end as effective_from,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(location_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'customer_locations') }}
    where nullif(trim(location_id), '') is not null
      and nullif(trim(customer_id), '') is not null
)
select
    location_id,
    customer_id,
    country,
    state,
    city,
    postal_code,
    effective_from,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and exists (
      select 1 from {{ ref('stg_customers') }} customers
      where customers.customer_id = cleaned.customer_id
  )
