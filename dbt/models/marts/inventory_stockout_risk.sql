select
    products.product_id,
    products.product_name,
    categories.category_name,
    inventory.warehouse_location,
    max(dates.date_day) as latest_snapshot_date,
    min(inventory.available_quantity) as min_available_quantity,
    max(case when inventory.stockout_risk_flag then 1 else 0 end) = 1 as stockout_risk_flag,
    max(case when inventory.inventory_mismatch_flag then 1 else 0 end) = 1 as inventory_mismatch_flag
from {{ ref('fact_inventory_snapshot') }} inventory
join {{ ref('dim_product') }} products using (product_key)
left join {{ ref('dim_product_category') }} categories using (product_category_key)
join {{ ref('dim_date') }} dates using (date_key)
group by 1, 2, 3, 4
