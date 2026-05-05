select *
from {{ ref('stg_payments') }}
where payment_status not in ('paid', 'failed', 'refunded', 'authorized', 'chargeback')
