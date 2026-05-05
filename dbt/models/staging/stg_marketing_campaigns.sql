with cleaned as (
    select
        nullif(trim(campaign_id), '') as campaign_id,
        initcap(trim(campaign_name)) as campaign_name,
        lower(trim(channel)) as channel,
        case
            when trim(start_date) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(start_date), 'YYYY-MM-DD')
            when trim(start_date) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(start_date), 'MM/DD/YYYY')
            when trim(start_date) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(start_date), 'YYYY/MM/DD')
            when trim(start_date) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(start_date), 'DD-MM-YYYY')
            else null
        end as start_date,
        case
            when trim(end_date) ~ '^\d{4}-\d{2}-\d{2}$' then to_date(trim(end_date), 'YYYY-MM-DD')
            when trim(end_date) ~ '^\d{2}/\d{2}/\d{4}$' then to_date(trim(end_date), 'MM/DD/YYYY')
            when trim(end_date) ~ '^\d{4}/\d{2}/\d{2}$' then to_date(trim(end_date), 'YYYY/MM/DD')
            when trim(end_date) ~ '^\d{2}-\d{2}-\d{4}$' then to_date(trim(end_date), 'DD-MM-YYYY')
            else null
        end as end_date,
        case when trim(spend_amount) ~ '^-?[0-9]+(\.[0-9]+)?$' then greatest(trim(spend_amount)::numeric(18, 2), 0) else 0 end as spend_amount,
        source_file_name,
        batch_id,
        pipeline_run_id,
        loaded_at,
        row_number() over (partition by lower(trim(campaign_id)) order by loaded_at desc) as row_rank
    from {{ source('raw', 'marketing_campaigns') }}
    where nullif(trim(campaign_id), '') is not null
)
select
    campaign_id,
    campaign_name,
    case when channel in ('web', 'mobile_app', 'store', 'marketplace', 'email', 'social') then channel else 'other' end as channel,
    start_date,
    end_date,
    spend_amount,
    source_file_name,
    batch_id,
    pipeline_run_id,
    loaded_at
from cleaned
where row_rank = 1
  and start_date is not null
  and end_date is not null
