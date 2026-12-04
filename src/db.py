import re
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


def short_error(exc):
    """One-line error message with host and user names removed, safe to log."""
    orig = getattr(exc, "orig", None)
    msg = str(orig if orig is not None else exc).strip()
    first = msg.splitlines()[0] if msg else exc.__class__.__name__
    if "failed:" in first:
        first = first.split("failed:", 1)[1].strip()
    first = re.sub(r'for user "[^"]*"', 'for user "<hidden>"', first)
    first = re.sub(r'host name "[^"]*"', 'host name "<hidden>"', first)
    first = re.sub(r'at "[^"]*"', 'at "<hidden>"', first)
    return first


def connect_with_retry(engine, label, log, attempts=3, wait_seconds=5):
    """Open a connection, retrying if the database is unreachable."""
    for attempt in range(1, attempts + 1):
        try:
            conn = engine.connect()
            log.info("Connected to %s (attempt %d)", label, attempt)
            return conn
        except OperationalError as exc:
            log.warning("Could not connect to %s (attempt %d of %d): %s",
                        label, attempt, attempts, short_error(exc))
            if attempt == attempts:
                log.error("Giving up on %s after %d attempts", label, attempts)
                raise
            time.sleep(wait_seconds)
