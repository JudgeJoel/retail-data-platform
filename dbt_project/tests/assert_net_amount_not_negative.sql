-- A custom test: returns any row that breaks the rule. Zero rows returned means the test passes.
select order_item_id, net_amount
from {{ ref('fact_order_items') }}
where net_amount < 0
