with clean_orders as (
    select distinct on (trim(order_id))
        trim(order_id) as order_id,
        trim(customer_id) as customer_id,
        lower(trim(order_status)) as order_status,
        lower(trim(channel)) as channel,
        nullif(trim(campaign_id), '') as campaign_id,
        case when trim(order_total) ~ '^-?[0-9]+(\.[0-9]+)?$' then trim(order_total)::numeric else 0 end as order_total
    from raw.orders
    where trim(order_id) <> ''
    order by trim(order_id), loaded_at desc
),
paid_orders as (
    select distinct trim(order_id) as order_id
    from raw.payments
    where lower(trim(payment_status)) in ('paid', 'authorized', 'refunded')
),
refunds as (
    select
        trim(order_id) as order_id,
        sum(case when trim(refund_amount) ~ '^-?[0-9]+(\.[0-9]+)?$' then greatest(trim(refund_amount)::numeric, 0) else 0 end) as refund_amount
    from raw.returns
    group by 1
)
select
    channel,
    count(*) as order_count,
    sum(greatest(order_total - coalesce(refund_amount, 0), 0)) as corrected_net_revenue
from clean_orders
join paid_orders using (order_id)
left join refunds using (order_id)
where order_status not in ('cancelled', 'failed_payment')
group by 1
order by corrected_net_revenue desc;
