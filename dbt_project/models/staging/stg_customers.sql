select
    customer_id,
    trim(first_name) as first_name,
    trim(last_name) as last_name,
    lower(trim(email)) as email,
    nullif(trim(phone), '') as phone,
    signup_date,
    is_active,
    updated_at
from {{ source('staging', 'customers') }}
