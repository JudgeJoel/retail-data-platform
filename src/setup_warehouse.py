import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

url = URL.create(
    "postgresql+psycopg2",
    username=os.getenv("WAREHOUSE_DB_USER"),
    password=os.getenv("WAREHOUSE_DB_PASSWORD"),
    host=os.getenv("WAREHOUSE_DB_HOST"),
    port=int(os.getenv("WAREHOUSE_DB_PORT")),
    database=os.getenv("WAREHOUSE_DB_NAME"),
)
engine = create_engine(url)

ddl = Path("sql/warehouse_ddl.sql").read_text()

with engine.begin() as conn:
    conn.exec_driver_sql(ddl)
    rows = conn.execute(text(
        "select table_schema, table_name from information_schema.tables "
        "where table_schema in ('staging', 'analytics') order by 1, 2"
    )).fetchall()

for schema, table in rows:
    print(f"{schema}.{table}")
