select
    {{ generate_surrogate_key(['snapshot_id']) }} as fact_inventory_snapshot_key,
    snapshot_id,
    {{ generate_surrogate_key(['product_id']) }} as product_key,
    to_char(snapshot_date, 'YYYYMMDD')::integer as date_key,
    warehouse_location,
    quantity_on_hand,
    reserved_quantity,
    available_quantity,
    inventory_mismatch_flag,
    stockout_risk_flag,
    pipeline_run_id,
    loaded_at
from {{ ref('int_inventory_reconciliation') }}
