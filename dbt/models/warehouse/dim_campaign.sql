select
    {{ generate_surrogate_key(["'unattributed'"]) }} as campaign_key,
    'unattributed' as campaign_id,
    'Unattributed' as campaign_name,
    'unknown' as channel,
    null::date as start_date,
    null::date as end_date,
    0::numeric(18, 2) as spend_amount
union all
select
    {{ generate_surrogate_key(['campaign_id']) }} as campaign_key,
    campaign_id,
    campaign_name,
    channel,
    start_date,
    end_date,
    spend_amount
from {{ ref('stg_marketing_campaigns') }}
