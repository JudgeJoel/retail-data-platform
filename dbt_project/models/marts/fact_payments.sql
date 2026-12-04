select
    pay.payment_id,
    pay.order_id,
    c.customer_key,
    to_char(pay.paid_at, 'YYYYMMDD')::int as paid_date_key,
    pay.payment_method,
    pay.payment_status,
    pay.amount
from {{ ref('stg_payments') }} pay
join {{ ref('stg_orders') }} o
    on o.order_id = pay.order_id
left join {{ ref('dim_customer') }} c
    on c.customer_id = o.customer_id
