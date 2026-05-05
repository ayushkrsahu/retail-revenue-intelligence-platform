with payment_flags as (
    select
        order_id,
        bool_or(successful_payment_flag) as successful_payment_flag,
        bool_or(failed_payment_flag) as failed_payment_flag,
        sum(paid_amount) as total_paid_amount
    from {{ ref('int_valid_payments') }}
    group by 1
),
return_totals as (
    select
        order_id,
        sum(refund_amount) as returned_revenue,
        count(*) as return_count
    from {{ ref('int_valid_returns') }}
    group by 1
),
adjusted as (
    select
        orders.order_id,
        orders.customer_id,
        orders.order_date,
        orders.order_status,
        orders.channel,
        orders.campaign_id,
        orders.currency,
        orders.order_total as gross_revenue,
        coalesce(payments.total_paid_amount, 0) as total_paid_amount,
        coalesce(payments.successful_payment_flag, false) as successful_payment_flag,
        coalesce(payments.failed_payment_flag, false) as failed_payment_flag,
        coalesce(returns.returned_revenue, 0) as returned_revenue,
        coalesce(returns.return_count, 0) as return_count,
        case
            when orders.order_status = 'cancelled' then orders.order_total
            else 0
        end as cancelled_order_revenue,
        case
            when orders.order_status = 'failed_payment' or coalesce(payments.successful_payment_flag, false) = false then orders.order_total
            else 0
        end as failed_payment_revenue
    from {{ ref('int_valid_orders') }} orders
    left join payment_flags payments using (order_id)
    left join return_totals returns using (order_id)
)
select
    *,
    case
        when order_status = 'cancelled' then 0
        when order_status = 'failed_payment' then 0
        when successful_payment_flag = false then 0
        else greatest(gross_revenue - returned_revenue, 0)
    end::numeric(18, 2) as corrected_net_revenue,
    greatest(
        gross_revenue -
        case
            when order_status = 'cancelled' then 0
            when order_status = 'failed_payment' then 0
            when successful_payment_flag = false then 0
            else greatest(gross_revenue - returned_revenue, 0)
        end,
        0
    )::numeric(18, 2) as revenue_overstatement_amount,
    case
        when order_status = 'cancelled' then 'cancelled_order'
        when order_status = 'failed_payment' or successful_payment_flag = false then 'failed_or_missing_payment'
        when returned_revenue > 0 then 'returned_order_adjustment'
        else 'none'
    end as primary_adjustment_reason
from adjusted
