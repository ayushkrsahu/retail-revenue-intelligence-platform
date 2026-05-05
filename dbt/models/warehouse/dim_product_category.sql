with categories as (
    select distinct
        category_id,
        category_name,
        parent_category_id,
        parent_category_name
    from {{ ref('int_product_category_standardization') }}
    where category_id is not null
)
select
    {{ generate_surrogate_key(['category_id']) }} as product_category_key,
    category_id,
    category_name,
    parent_category_id,
    parent_category_name
from categories
