select
    products.product_id,
    products.product_name,
    products.category_id,
    coalesce(categories.category_name, 'Unknown') as category_name,
    categories.parent_category_id,
    parent_categories.category_name as parent_category_name,
    products.supplier_id,
    coalesce(suppliers.supplier_name, 'Unknown Supplier') as supplier_name,
    coalesce(suppliers.country, 'UNKNOWN') as supplier_country,
    products.base_price,
    products.active_flag,
    products.source_file_name,
    products.batch_id,
    products.pipeline_run_id,
    products.loaded_at
from {{ ref('stg_products') }} products
left join {{ ref('stg_product_categories') }} categories
  on categories.category_id = products.category_id
left join {{ ref('stg_product_categories') }} parent_categories
  on parent_categories.category_id = categories.parent_category_id
left join {{ ref('stg_suppliers') }} suppliers
  on suppliers.supplier_id = products.supplier_id
