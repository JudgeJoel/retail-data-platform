import sys
sys.path.insert(0, "src")

from sqlalchemy import text
import db
from logger import get_logger

log = get_logger()

with db.connect_with_retry(db.source_engine(), "source", log) as conn:
    log.info("source ok, orders = %s", conn.execute(text("select count(*) from shop.orders")).scalar())

with db.connect_with_retry(db.warehouse_engine(), "warehouse", log) as conn:
    log.info("warehouse ok, database = %s", conn.execute(text("select current_database()")).scalar())
