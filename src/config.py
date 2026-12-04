import os
from dotenv import load_dotenv

load_dotenv()


def _get(name):
    value = os.getenv(name)
    if value is None or value == "":
        raise RuntimeError(f"Missing environment variable: {name}. Check your .env file.")
    return value


SOURCE = {
    "host": _get("SOURCE_DB_HOST"),
    "port": int(_get("SOURCE_DB_PORT")),
    "name": _get("SOURCE_DB_NAME"),
    "user": _get("SOURCE_DB_USER"),
    "password": _get("SOURCE_DB_PASSWORD"),
}

WAREHOUSE = {
    "host": _get("WAREHOUSE_DB_HOST"),
    "port": int(_get("WAREHOUSE_DB_PORT")),
    "name": _get("WAREHOUSE_DB_NAME"),
    "user": _get("WAREHOUSE_DB_USER"),
    "password": _get("WAREHOUSE_DB_PASSWORD"),
}
