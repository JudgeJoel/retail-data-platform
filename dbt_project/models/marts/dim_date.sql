select
    to_char(d, 'YYYYMMDD')::int as date_key,
    d::date as full_date,
    extract(year from d)::int as year,
    extract(quarter from d)::int as quarter,
    extract(month from d)::int as month,
    trim(to_char(d, 'Month')) as month_name,
    extract(isodow from d)::int as day_of_week,
    extract(isodow from d) in (6, 7) as is_weekend
from generate_series('2025-01-01'::date, '2027-12-31'::date, interval '1 day') as d
