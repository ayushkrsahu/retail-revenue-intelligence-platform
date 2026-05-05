with cleaned as (
    select
        nullif(trim(supplier_id), '') as supplier_id,
        initcap(trim(supplier_name)) as supplier_name,
        case
            when upper(trim(country)) in ('US', 'USA', 'UNITED STATES') then 'US'
            else upper(trim(country))
        end as country,
        upper(nullif(trim(rating), '')) as rating,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(supplier_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'suppliers') }}
    where nullif(trim(supplier_id), '') is not null
)
select
    supplier_id,
    supplier_name,
    country,
    coalesce(rating, 'UNRATED') as rating,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
