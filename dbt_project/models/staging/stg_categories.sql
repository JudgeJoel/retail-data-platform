select
    category_id,
    trim(category_name) as category_name
from {{ source('staging', 'categories') }}
