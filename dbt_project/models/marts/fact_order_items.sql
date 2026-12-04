select
    oi.order_item_id,
    oi.order_id,
    c.customer_key,
    p.product_key,
    to_char(o.order_date, 'YYYYMMDD')::int as order_date_key,
    o.status as order_status,
    oi.quantity,
    oi.unit_price,
    oi.discount_pct,
    round(oi.quantity * oi.unit_price * (1 - oi.discount_pct / 100.0), 2) as net_amount
from {{ ref('stg_order_items') }} oi
join {{ ref('stg_orders') }} o
    on o.order_id = oi.order_id
left join {{ ref('dim_customer') }} c
    on c.customer_id = o.customer_id
left join {{ ref('dim_product') }} p
    on p.product_id = oi.product_id
where oi.is_valid_line
