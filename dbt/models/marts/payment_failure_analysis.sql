select
    methods.payment_method_group,
    methods.payment_method,
    payments.payment_status,
    count(*) as payment_count,
    sum(payments.paid_amount)::numeric(18, 2) as paid_amount,
    round(avg(case when payments.failed_payment_flag then 1 else 0 end) * 100, 2) as failure_rate_percentage
from {{ ref('fact_payments') }} payments
join {{ ref('dim_payment_method') }} methods using (payment_method_key)
group by 1, 2, 3
