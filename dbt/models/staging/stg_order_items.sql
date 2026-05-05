with cleaned as (
    select
        nullif(trim(order_item_id), '') as order_item_id,
        nullif(trim(order_id), '') as order_id,
        nullif(trim(product_id), '') as product_id,
        case when trim(quantity) ~ '^-?[0-9]+$' then trim(quantity)::integer end as quantity,
        case when trim(unit_price) ~ '^-?[0-9]+(\.[0-9]+)?$' then trim(unit_price)::numeric(18, 2) end as unit_price,
        case when trim(discount_amount) ~ '^-?[0-9]+(\.[0-9]+)?$' then greatest(trim(discount_amount)::numeric(18, 2), 0) else 0 end as discount_amount,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(order_item_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'order_items') }}
    where nullif(trim(order_item_id), '') is not null
)
select
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    discount_amount,
    (quantity * unit_price - discount_amount)::numeric(18, 2) as gross_item_revenue,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and order_id is not null
  and product_id is not null
  and quantity > 0
  and unit_price > 0
  and exists (select 1 from {{ ref('stg_orders') }} orders where orders.order_id = cleaned.order_id)
  and exists (select 1 from {{ ref('stg_products') }} products where products.product_id = cleaned.product_id)
