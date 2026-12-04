import sys
sys.path.insert(0, "src")
from sqlalchemy import text
import db

with db.warehouse_engine().connect() as conn:
    lo, hi, n = conn.execute(text(
        "select min(discount_pct), max(discount_pct), count(distinct discount_pct) "
        "from staging.order_items")).one()
    print(f"discount_pct: min={lo} max={hi} distinct values={n}")
    print("\norder_id | order total | gross | net (if 0-100) | net (if 0-1)")
    rows = conn.execute(text("""
        with items as (
            select order_id,
                   sum(quantity * unit_price) as gross,
                   sum(quantity * unit_price * (1 - discount_pct / 100.0)) as net_pct,
                   sum(quantity * unit_price * (1 - discount_pct)) as net_frac
            from staging.order_items
            where quantity > 0
            group by order_id)
        select o.order_id, o.total_amount, round(i.gross, 2),
               round(i.net_pct, 2), round(i.net_frac, 2)
        from staging.orders o join items i on i.order_id = o.order_id
        order by o.order_id limit 5""")).fetchall()
    for r in rows:
        print(" | ".join(str(x) for x in r))
