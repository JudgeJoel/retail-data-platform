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
with engine.connect() as conn:
    count = conn.execute(text("select count(*) from shop.customers")).scalar()
    print("Connected. Rows in shop.customers:", count)
