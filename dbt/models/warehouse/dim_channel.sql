with channels as (
    select channel as channel_name from {{ ref('stg_orders') }}
    union
    select channel as channel_name from {{ ref('stg_marketing_campaigns') }}
    union
    select 'unknown' as channel_name
)
select
    {{ generate_surrogate_key(['channel_name']) }} as channel_key,
    channel_name,
    case
        when channel_name in ('web', 'mobile_app', 'marketplace') then 'digital'
        when channel_name = 'store' then 'physical'
        else 'other'
    end as channel_group
from channels
where channel_name is not null
