with dates as (
    select order_date as date_day from {{ ref('stg_orders') }}
    union
    select payment_date as date_day from {{ ref('stg_payments') }}
    union
    select return_date as date_day from {{ ref('stg_returns') }}
    union
    select snapshot_date as date_day from {{ ref('stg_inventory_snapshots') }}
    union
    select event_date as date_day from {{ ref('stg_web_events') }}
)
select
    to_char(date_day, 'YYYYMMDD')::integer as date_key,
    date_day,
    extract(year from date_day)::integer as year,
    extract(quarter from date_day)::integer as quarter,
    extract(month from date_day)::integer as month,
    extract(day from date_day)::integer as day_of_month,
    extract(isodow from date_day)::integer as iso_day_of_week,
    trim(to_char(date_day, 'Day')) as day_name,
    date_trunc('week', date_day)::date as week_start_date,
    date_trunc('month', date_day)::date as month_start_date
from dates
where date_day is not null
