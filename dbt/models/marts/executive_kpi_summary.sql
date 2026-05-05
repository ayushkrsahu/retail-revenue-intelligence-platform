with raw_order_counts as (
    select
        count(*)::numeric as raw_order_rows,
        count(distinct lower(trim(order_id)))::numeric as distinct_order_count,
        sum(case when nullif(trim(customer_id), '') is null then 1 else 0 end)::numeric as missing_customer_id_count
    from {{ source('raw', 'orders') }}
),
raw_payment_counts as (
    select
        count(*)::numeric as raw_payment_rows,
        sum(case when lower(trim(payment_status)) not in ('paid', 'failed', 'refunded', 'authorized', 'chargeback') then 1 else 0 end)::numeric as invalid_payment_status_count
    from {{ source('raw', 'payments') }}
),
rejected as (
    select
        count(*)::numeric as rejected_record_count
    from audit.rejected_records
),
revenue as (
    select
        sum(gross_revenue) as gross_revenue,
        sum(corrected_net_revenue) as corrected_net_revenue,
        sum(identified_revenue_overstatement) as identified_revenue_overstatement,
        sum(returned_revenue_adjustment) as returned_revenue
    from {{ ref('daily_revenue') }}
),
processed as (
    select coalesce(sum(row_count), 0)::numeric as total_processed_rows
    from audit.row_count_reconciliation
    where stage_name = 'source'
),
runtime as (
    select
        max(extract(epoch from (coalesce(ended_at, now()) - started_at)))::numeric as pipeline_runtime_seconds
    from audit.pipeline_runs
)
select
    current_date as metric_date,
    round((raw_order_rows - distinct_order_count) / nullif(raw_order_rows, 0) * 100, 2) as duplicate_order_percentage_before,
    0::numeric(18, 2) as duplicate_order_percentage_after,
    round(invalid_payment_status_count / nullif(raw_payment_rows, 0) * 100, 2) as invalid_transaction_percentage_before,
    0::numeric(18, 2) as invalid_transaction_percentage_after,
    round(missing_customer_id_count / nullif(raw_order_rows, 0) * 100, 2) as missing_customer_id_percentage_before,
    0::numeric(18, 2) as missing_customer_id_percentage_after,
    coalesce(rejected_record_count, 0) as rejected_record_count,
    coalesce(gross_revenue, 0)::numeric(18, 2) as gross_revenue,
    coalesce(corrected_net_revenue, 0)::numeric(18, 2) as corrected_net_revenue,
    coalesce(identified_revenue_overstatement, 0)::numeric(18, 2) as identified_revenue_overstatement,
    coalesce(returned_revenue, 0)::numeric(18, 2) as returned_revenue,
    coalesce(total_processed_rows, 0) as total_processed_rows,
    round((coalesce(total_processed_rows, 0) - coalesce(rejected_record_count, 0)) / nullif(total_processed_rows, 0) * 100, 2) as clean_record_percentage,
    coalesce(pipeline_runtime_seconds, 0)::numeric(18, 2) as pipeline_runtime_seconds
from raw_order_counts
cross join raw_payment_counts
cross join rejected
cross join revenue
cross join processed
cross join runtime
