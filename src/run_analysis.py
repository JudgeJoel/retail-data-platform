import re
import sys
from pathlib import Path

sys.path.insert(0, "src")
import db

wanted = sys.argv[1] if len(sys.argv) > 1 else None

sql_text = Path("sql/analysis_queries.sql").read_text()
parts = re.split(r"(?m)^-- QUERY ", sql_text)[1:]

with db.warehouse_engine().connect() as conn:
    for part in parts:
        title = part.splitlines()[0]
        number = title.split(":")[0].strip()
        if wanted and number != wanted:
            continue

        result = conn.exec_driver_sql(("-- QUERY " + part).replace("%", "%%"))
        rows = result.fetchall()
        limit = None if wanted else 12
        shown = rows if limit is None else rows[:limit]

        print(f"\n=== QUERY {title} ({len(rows)} rows) ===")
        print(" | ".join(result.keys()))
        for row in shown:
            print(" | ".join(str(x) for x in row))
        if limit and len(rows) > limit:
            print(f"... (first {limit} rows shown; run with the query number to see all)")
