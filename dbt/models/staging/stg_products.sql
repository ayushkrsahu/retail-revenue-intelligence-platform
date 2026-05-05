with cleaned as (
    select
        nullif(trim(product_id), '') as product_id,
        initcap(trim(product_name)) as product_name,
        nullif(trim(category_id), '') as category_id,
        nullif(trim(supplier_id), '') as supplier_id,
        case when trim(base_price) ~ '^-?[0-9]+(\.[0-9]+)?$' then trim(base_price)::numeric(18, 2) end as base_price,
        case
            when lower(trim(active_flag)) in ('true', 'yes', '1') then true
            when lower(trim(active_flag)) in ('false', 'no', '0') then false
            else null
        end as active_flag,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(product_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'products') }}
    where nullif(trim(product_id), '') is not null
)
select
    product_id,
    product_name,
    category_id,
    supplier_id,
    base_price,
    coalesce(active_flag, true) as active_flag,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and base_price > 0
