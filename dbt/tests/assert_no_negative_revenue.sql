select *
from {{ ref('daily_revenue') }}
where corrected_net_revenue < 0
