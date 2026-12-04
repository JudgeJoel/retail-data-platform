import sys
import time
from datetime import datetime, timezone

from sqlalchemy import text

import db
import extract
import load
from logger import get_logger

CHUNK_SIZE = 1000

# (table, primary key, load mode)
TABLES = [
    ("categories", "category_id", "full"),
    ("customers", "customer_id", "full"),
    ("addresses", "address_id", "full"),
    ("products", "product_id", "full"),
    ("orders", "order_id", "incremental"),
    ("order_items", "order_item_id", "incremental"),
    ("payments", "payment_id", "incremental"),
]


def run_table(src, wh_engine, table, pk, mode, run_start, log):
    started = time.time()
    rows_read = 0
    newest = None

    # One transaction per table: data and watermark are saved together or not at all.
    with wh_engine.begin() as wh:
        cols = load.get_columns(wh, table)
        incremental = mode == "incremental"
        since = load.get_watermark(wh, table) if incremental else None

        if incremental:
            future = extract.count_future(src, table, run_start)
            if future:
                log.warning("%s: %d rows have updated_at after the run start and were skipped",
                            table, future)
        else:
            wh.execute(text(f"truncate staging.{table}"))

        for chunk in extract.read_chunks(src, table, cols, CHUNK_SIZE,
                                         since=since, until=run_start,
                                         incremental=incremental):
            load.upsert_rows(wh, table, cols, pk, chunk)
            rows_read += len(chunk)
            stamps = [r["updated_at"] for r in chunk if r["updated_at"] is not None]
            if stamps:
                chunk_max = max(stamps)
                newest = chunk_max if newest is None else max(newest, chunk_max)

        if incremental and newest is not None:
            load.set_watermark(wh, table, newest)

    log.info("%s | mode=%s | rows read=%d | rows loaded=%d | %.1fs | watermark=%s",
             table, mode, rows_read, rows_read, time.time() - started,
             newest if incremental else "n/a")


def main():
    log = get_logger()
    run_start = datetime.now(timezone.utc)
    log.info("=== Pipeline run started (cutoff %s) ===", run_start.isoformat())
    failures = []

    try:
        src_engine = db.source_engine()
        wh_engine = db.warehouse_engine()
        with db.connect_with_retry(wh_engine, "warehouse", log):
            pass
        with db.connect_with_retry(src_engine, "source", log) as src:
            for table, pk, mode in TABLES:
                try:
                    run_table(src, wh_engine, table, pk, mode, run_start, log)
                except Exception as exc:
                    src.rollback()
                    log.error("FAILED %s: %s", table, str(exc).splitlines()[0])
                    failures.append(table)
    except Exception as exc:
        log.error("Run aborted: %s", str(exc).splitlines()[0])
        log.info("=== Pipeline run finished: ABORTED ===")
        sys.exit(1)

    if failures:
        log.info("=== Pipeline run finished with failures: %s ===", ", ".join(failures))
        sys.exit(1)
    log.info("=== Pipeline run finished: OK ===")


if __name__ == "__main__":
    main()
