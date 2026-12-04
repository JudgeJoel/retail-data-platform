with default_address as (
    select
        customer_id,
        city,
        state,
        row_number() over (
            partition by customer_id
            order by is_default desc nulls last, address_id
        ) as rn
    from {{ ref('stg_addresses') }}
)

select
    row_number() over (order by c.customer_id) as customer_key,
    c.customer_id,
    trim(concat_ws(' ', c.first_name, c.last_name)) as full_name,
    c.email,
    c.phone,
    c.signup_date,
    c.is_active,
    a.city,
    a.state
from {{ ref('stg_customers') }} c
left join default_address a
    on a.customer_id = c.customer_id and a.rn = 1
