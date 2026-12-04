select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    case
        when lower(trim(status)) in ('completed', 'complete') then 'completed'
        else lower(trim(status))
    end as status,
    total_amount,
    (total_amount < 0) as is_negative_total,
    updated_at
from {{ source('staging', 'orders') }}
