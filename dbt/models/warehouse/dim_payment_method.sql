select distinct
    {{ generate_surrogate_key(['payment_method']) }} as payment_method_key,
    payment_method,
    case
        when payment_method in ('card', 'wallet') then 'digital'
        when payment_method in ('bank_transfer', 'gift_card') then 'account'
        when payment_method = 'cod' then 'cash_on_delivery'
        else 'other'
    end as payment_method_group
from {{ ref('stg_payments') }}
