select
    product_id,
    category_id,
    sku,
    trim(product_name) as product_name,
    unit_price,
    cost_price,
    is_active,
    updated_at
from {{ source('staging', 'products') }}
