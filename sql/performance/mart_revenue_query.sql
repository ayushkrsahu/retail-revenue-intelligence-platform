select
    channel_name,
    sum(order_count) as order_count,
    sum(corrected_net_revenue) as corrected_net_revenue
from marts.daily_revenue
group by 1
order by corrected_net_revenue desc;
