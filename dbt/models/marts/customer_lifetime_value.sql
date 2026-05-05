select
    customers.customer_id,
    customers.email,
    customers.first_name,
    customers.last_name,
    count(distinct sales.order_id) as order_count,
    sum(sales.corrected_net_revenue)::numeric(18, 2) as corrected_lifetime_value,
    avg(sales.corrected_net_revenue)::numeric(18, 2) as avg_corrected_item_revenue,
    min(dates.date_day) as first_order_date,
    max(dates.date_day) as most_recent_order_date
from {{ ref('fact_sales') }} sales
join {{ ref('dim_customer') }} customers using (customer_key)
join {{ ref('dim_date') }} dates using (date_key)
group by 1, 2, 3, 4
