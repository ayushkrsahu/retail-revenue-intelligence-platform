select
    dates.date_day as revenue_date,
    channels.channel_name,
    campaigns.campaign_id,
    campaigns.campaign_name,
    count(distinct sales.order_id) as order_count,
    sum(sales.gross_item_revenue)::numeric(18, 2) as gross_revenue,
    sum(sales.corrected_net_revenue)::numeric(18, 2) as corrected_net_revenue,
    greatest(sum(sales.gross_item_revenue) - sum(sales.corrected_net_revenue), 0)::numeric(18, 2) as identified_revenue_overstatement,
    sum(case when sales.primary_adjustment_reason = 'returned_order_adjustment' then sales.gross_item_revenue - sales.corrected_net_revenue else 0 end)::numeric(18, 2) as returned_revenue_adjustment
from {{ ref('fact_sales') }} sales
join {{ ref('dim_date') }} dates using (date_key)
join {{ ref('dim_channel') }} channels using (channel_key)
join {{ ref('dim_campaign') }} campaigns using (campaign_key)
group by 1, 2, 3, 4
