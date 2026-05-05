select *
from {{ ref('executive_kpi_summary') }}
where corrected_net_revenue > gross_revenue
   or identified_revenue_overstatement < 0
