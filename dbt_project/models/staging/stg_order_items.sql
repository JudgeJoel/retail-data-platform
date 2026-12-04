select
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    discount_pct,
    (quantity > 0) as is_valid_line,
    updated_at
from {{ source('staging', 'order_items') }}
