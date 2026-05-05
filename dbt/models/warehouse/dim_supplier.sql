with suppliers as (
    select distinct
        supplier_id,
        supplier_name,
        supplier_country
    from {{ ref('int_product_category_standardization') }}
    where supplier_id is not null
)
select
    {{ generate_surrogate_key(['supplier_id']) }} as supplier_key,
    supplier_id,
    supplier_name,
    supplier_country
from suppliers
