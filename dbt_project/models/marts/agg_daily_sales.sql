{{ config(
    materialized='incremental',
    unique_key=['order_date_key', 'order_status']
) }}

select
    order_date_key,
    order_status,
    count(distinct order_id) as orders,
    sum(quantity) as units_sold,
    sum(net_amount) as net_revenue
from {{ ref('fact_order_items') }}
{% if is_incremental() %}
where order_date_key >= (
    select to_char(to_date(max(order_date_key)::text, 'YYYYMMDD') - 7, 'YYYYMMDD')::int
    from {{ this }}
)
{% endif %}
group by order_date_key, order_status
