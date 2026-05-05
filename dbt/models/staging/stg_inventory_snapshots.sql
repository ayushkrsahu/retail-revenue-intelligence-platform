with cleaned as (
    select
        nullif(trim(snapshot_id), '') as snapshot_id,
        nullif(trim(product_id), '') as product_id,
        lower(trim(warehouse_location)) as warehouse_location,
        case
            when trim(snapshot_date) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(snapshot_date), 'YYYY-MM-DD')
            when trim(snapshot_date) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(snapshot_date), 'MM/DD/YYYY')
            when trim(snapshot_date) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(snapshot_date), 'YYYY/MM/DD')
            when trim(snapshot_date) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(snapshot_date), 'DD-MM-YYYY')
            else null
        end as snapshot_date,
        case when trim(quantity_on_hand) ~ '^-?[0-9]+$' then trim(quantity_on_hand)::integer end as quantity_on_hand,
        case when trim(reserved_quantity) ~ '^-?[0-9]+$' then trim(reserved_quantity)::integer end as reserved_quantity,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(snapshot_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'inventory_snapshots') }}
    where nullif(trim(snapshot_id), '') is not null
)
select
    snapshot_id,
    product_id,
    warehouse_location,
    snapshot_date,
    quantity_on_hand,
    reserved_quantity,
    reserved_quantity > quantity_on_hand as inventory_mismatch_flag,
    greatest(quantity_on_hand - reserved_quantity, 0) as available_quantity,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and product_id is not null
  and snapshot_date is not null
  and quantity_on_hand >= 0
  and reserved_quantity >= 0
