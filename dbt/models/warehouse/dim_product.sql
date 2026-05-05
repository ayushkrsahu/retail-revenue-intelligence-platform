select
    {{ generate_surrogate_key(['product_id']) }} as product_key,
    product_id,
    product_name,
    {{ generate_surrogate_key(['category_id']) }} as product_category_key,
    {{ generate_surrogate_key(['supplier_id']) }} as supplier_key,
    category_id,
    supplier_id,
    base_price,
    active_flag,
    pipeline_run_id,
    loaded_at
from {{ ref('int_product_category_standardization') }}
