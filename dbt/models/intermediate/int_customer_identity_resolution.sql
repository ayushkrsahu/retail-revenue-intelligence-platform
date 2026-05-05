with email_groups as (
    select
        coalesce(email, customer_id) as identity_key,
        min(customer_id) as resolved_customer_id,
        count(*) as matched_customer_count
    from {{ ref('stg_customers') }}
    group by 1
)
select
    groups.resolved_customer_id,
    customers.customer_id,
    groups.identity_key,
    customers.email,
    customers.first_name,
    customers.last_name,
    customers.customer_status,
    groups.matched_customer_count,
    customers.source_file_name,
    customers.batch_id,
    customers.pipeline_run_id,
    customers.loaded_at
from email_groups groups
join {{ ref('stg_customers') }} customers
  on customers.customer_id = groups.resolved_customer_id
