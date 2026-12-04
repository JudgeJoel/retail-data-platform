select
    o.order_id,
    o.customer_id,
    o.shipping_address_id,
    o.order_date,
    coalesce(m.clean_status, lower(trim(o.status))) as status,
    o.total_amount,
    (o.total_amount < 0) as is_negative_total,
    o.updated_at
from {{ source('staging', 'orders') }} o
left join {{ ref('order_status_map') }} m
    on m.raw_status = trim(o.status)
