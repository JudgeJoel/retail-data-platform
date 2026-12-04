import time
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.exc import OperationalError

import config


def _url(cfg, driver="postgresql+psycopg2"):
    return URL.create(
        driver,
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=cfg["port"],
        database=cfg["name"],
    )


def source_engine():
    return create_engine(
        _url(config.SOURCE),
        connect_args={"sslmode": "require"},
        pool_pre_ping=True,
    )


def warehouse_engine():
    return create_engine(_url(config.WAREHOUSE), pool_pre_ping=True)


def connect_with_retry(engine, label, log, attempts=3, wait_seconds=5):
    """Open a connection, retrying if the database is unreachable."""
    for attempt in range(1, attempts + 1):
        try:
            conn = engine.connect()
            log.info("Connected to %s (attempt %d)", label, attempt)
            return conn
        except OperationalError as exc:
            log.warning("Could not connect to %s (attempt %d of %d): %s",
                        label, attempt, attempts, str(exc).splitlines()[0])
            if attempt == attempts:
                log.error("Giving up on %s after %d attempts", label, attempts)
                raise
            time.sleep(wait_seconds)
