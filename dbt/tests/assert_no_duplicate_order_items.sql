select order_item_id
from {{ ref('stg_order_items') }}
group by 1
having count(*) > 1
