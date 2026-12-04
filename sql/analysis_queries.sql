-- Analysis queries on the analytics schema (star schema built by dbt).
-- Revenue definition: net_amount of order lines whose order is not cancelled, refunded or pending.

-- QUERY 1: Monthly revenue and change versus the previous month
-- Interpretation: (Revenue roughly tripled from about 2.8 million in March to 8.9 million in October, and the odd February jump and November dip look like partial months rather than real swings.)
with monthly as (
    select d.year, d.month, d.month_name, sum(f.net_amount) as revenue
    from analytics.fact_order_items f
    join analytics.dim_date d on d.date_key = f.order_date_key
    where f.order_status not in ('cancelled', 'refunded', 'pending')
    group by d.year, d.month, d.month_name
)
select
    year, month, month_name,
    round(revenue, 2) as revenue,
    round(lag(revenue) over (order by year, month), 2) as prev_month_revenue,
    round(100.0 * (revenue - lag(revenue) over (order by year, month))
          / nullif(lag(revenue) over (order by year, month), 0), 1) as change_pct
from monthly
order by year, month;

-- QUERY 2: Top 5 products by revenue within each category
-- Interpretation: (Smart Watch is the top seller overall at 4.39 million, while the best book, Paperback Novel, brings in only 0.58 million.)
with product_revenue as (
    select p.product_key, p.product_name, p.category_name, sum(f.net_amount) as revenue
    from analytics.fact_order_items f
    join analytics.dim_product p on p.product_key = f.product_key
    where f.order_status not in ('cancelled', 'refunded', 'pending')
    group by p.product_key, p.product_name, p.category_name
),
ranked as (
    select *, rank() over (partition by category_name order by revenue desc) as rank_in_category
    from product_revenue
)
select category_name, rank_in_category, product_name, round(revenue, 2) as revenue
from ranked
where rank_in_category <= 5
order by category_name, rank_in_category;

-- QUERY 3: Customer lifetime value and tier (Gold = top third, Silver = middle third, Bronze = bottom third)
-- Interpretation: (3I ranked 305 customers into Gold, Silver and Bronze, about 100 in each, and the biggest spender is Halima Salami at 622,750.)
with ltv as (
    select c.customer_key, c.full_name, sum(f.net_amount) as lifetime_value
    from analytics.fact_order_items f
    join analytics.dim_customer c on c.customer_key = f.customer_key
    where f.order_status not in ('cancelled', 'refunded', 'pending')
    group by c.customer_key, c.full_name
)
select
    customer_key, full_name,
    round(lifetime_value, 2) as lifetime_value,
    case ntile(3) over (order by lifetime_value desc)
        when 1 then 'Gold'
        when 2 then 'Silver'
        else 'Bronze'
    end as tier
from ltv
order by lifetime_value desc;

-- QUERY 4: Payment success rate by payment method (successful attempts divided by all attempts)
-- Interpretation: (Pay on delivery succeeds most often at 79.6% and card least at 75.3%, so the payment method makes only a 4.3-point difference.)
select
    payment_method,
    count(*) as attempts,
    count(*) filter (where payment_status = 'successful') as successful,
    round(100.0 * count(*) filter (where payment_status = 'successful') / count(*), 1) as success_rate_pct
from analytics.fact_payments
group by payment_method
order by success_rate_pct desc;

-- QUERY 5: New versus returning customers each month (new = the month of their first purchase)
-- Interpretation: (New customers shrank from 50 in February to 14 in November while returning customers climbed to 92 in October, so the business now runs mostly on repeat buyers.)
with customer_months as (
    select distinct f.customer_key, d.year, d.month
    from analytics.fact_order_items f
    join analytics.dim_date d on d.date_key = f.order_date_key
    where f.order_status not in ('cancelled', 'refunded', 'pending')
),
first_month as (
    select customer_key, min(year * 100 + month) as first_ym
    from customer_months
    group by customer_key
)
select
    cm.year, cm.month,
    count(*) filter (where cm.year * 100 + cm.month = fm.first_ym) as new_customers,
    count(*) filter (where cm.year * 100 + cm.month > fm.first_ym) as returning_customers
from customer_months cm
join first_month fm on fm.customer_key = cm.customer_key
group by cm.year, cm.month
order by cm.year, cm.month;
