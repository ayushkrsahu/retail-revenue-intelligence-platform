with revenue as (
    select
        campaign_key,
        count(distinct order_id) as order_count,
        sum(corrected_net_revenue) as corrected_revenue
    from {{ ref('fact_sales') }}
    group by 1
)
select
    campaigns.campaign_id,
    campaigns.campaign_name,
    campaigns.channel,
    campaigns.spend_amount,
    coalesce(revenue.order_count, 0) as attributed_order_count,
    coalesce(revenue.corrected_revenue, 0)::numeric(18, 2) as corrected_revenue,
    case
        when campaigns.spend_amount > 0
            then round((coalesce(revenue.corrected_revenue, 0) - campaigns.spend_amount) / campaigns.spend_amount, 4)
        else null
    end as corrected_roi
from {{ ref('dim_campaign') }} campaigns
left join revenue using (campaign_key)
