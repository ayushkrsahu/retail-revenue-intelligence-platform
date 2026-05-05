select
    inventory.snapshot_id,
    inventory.product_id,
    inventory.warehouse_location,
    inventory.snapshot_date,
    inventory.quantity_on_hand,
    inventory.reserved_quantity,
    inventory.available_quantity,
    inventory.inventory_mismatch_flag,
    inventory.available_quantity <= 10 as stockout_risk_flag,
    products.category_id,
    products.supplier_id,
    inventory.source_file_name,
    inventory.batch_id,
    inventory.pipeline_run_id,
    inventory.loaded_at
from {{ ref('stg_inventory_snapshots') }} inventory
left join {{ ref('stg_products') }} products
  on products.product_id = inventory.product_id
