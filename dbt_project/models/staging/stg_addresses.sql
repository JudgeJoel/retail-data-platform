select
    address_id,
    customer_id,
    trim(city) as city,
    trim(state) as state,
    trim(country) as country,
    is_default,
    updated_at
from {{ source('staging', 'addresses') }}
