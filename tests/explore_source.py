import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

url = URL.create(
    "postgresql+psycopg2",
    username=os.getenv("SOURCE_DB_USER"),
    password=os.getenv("SOURCE_DB_PASSWORD"),
    host=os.getenv("SOURCE_DB_HOST"),
    port=int(os.getenv("SOURCE_DB_PORT")),
    database=os.getenv("SOURCE_DB_NAME"),
)
engine = create_engine(url, connect_args={"sslmode": "require"})

def show(conn, title, sql):
    print(f"\n--- {title} ---")
    for row in conn.execute(text(sql)).fetchall():
        print(tuple(row))

tables = ["categories", "customers", "addresses", "products",
          "orders", "order_items", "payments"]

with engine.connect() as conn:
    print("ROW COUNTS AND UPDATED_AT RANGE")
    for t in tables:
        n, lo, hi = conn.execute(text(
            f"select count(*), min(updated_at), max(updated_at) from shop.{t}"
        )).one()
        print(f"{t:<12} {n:>8} rows   {lo}  ->  {hi}")

    show(conn, "order status values", "select status, count(*) from shop.orders group by status order by 2 desc")
    show(conn, "payment status values", "select payment_status, count(*) from shop.payments group by payment_status order by 2 desc")
    show(conn, "payment methods", "select payment_method, count(*) from shop.payments group by payment_method order by 2 desc")
    show(conn, "address countries", "select country, count(*) from shop.addresses group by country order by 2 desc")
    show(conn, "duplicate customer emails (top 5)", "select email, count(*) from shop.customers group by email having count(*) > 1 order by 2 desc limit 5")
    show(conn, "missing values in customers", "select count(*) filter (where email is null), count(*) filter (where phone is null), count(*) filter (where first_name is null) from shop.customers")
    show(conn, "bad numbers in order_items", "select count(*) filter (where quantity <= 0), count(*) filter (where unit_price <= 0), count(*) filter (where discount_pct < 0 or discount_pct > 100) from shop.order_items")
    show(conn, "orders with null or negative total", "select count(*) filter (where total_amount is null), count(*) filter (where total_amount < 0) from shop.orders")
