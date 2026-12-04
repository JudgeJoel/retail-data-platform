import sys
sys.path.insert(0, "src")
from sqlalchemy import text
import db

tables = ["categories", "customers", "addresses", "products",
          "orders", "order_items", "payments"]

src = db.source_engine()
wh = db.warehouse_engine()
with src.connect() as s, wh.connect() as w:
    print(f"{'table':<12} {'source':>8} {'staging':>8} {'diff':>6}")
    for t in tables:
        a = s.execute(text(f"select count(*) from shop.{t}")).scalar()
        b = w.execute(text(f"select count(*) from staging.{t}")).scalar()
        print(f"{t:<12} {a:>8} {b:>8} {a - b:>6}")
