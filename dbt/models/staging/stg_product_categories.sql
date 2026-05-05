with cleaned as (
    select
        nullif(trim(category_id), '') as category_id,
        initcap(trim(category_name)) as category_name,
        nullif(trim(parent_category_id), '') as parent_category_id,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(category_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'product_categories') }}
    where nullif(trim(category_id), '') is not null
)
select
    category_id,
    category_name,
    parent_category_id,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
