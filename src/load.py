from sqlalchemy import text


def get_columns(wh_conn, table):
    rows = wh_conn.execute(
        text(
            "select column_name from information_schema.columns "
            "where table_schema = 'staging' and table_name = :t "
            "and column_name <> '_loaded_at' order by ordinal_position"
        ),
        {"t": table},
    ).fetchall()
    return [r[0] for r in rows]


def get_watermark(wh_conn, table):
    return wh_conn.execute(
        text("select last_updated_at from staging.etl_watermark where table_name = :t"),
        {"t": table},
    ).scalar()


def set_watermark(wh_conn, table, value):
    wh_conn.execute(
        text(
            "insert into staging.etl_watermark (table_name, last_updated_at, last_run_at) "
            "values (:t, :v, now()) "
            "on conflict (table_name) do update "
            "set last_updated_at = excluded.last_updated_at, last_run_at = now()"
        ),
        {"t": table, "v": value},
    )


def upsert_rows(wh_conn, table, cols, pk, rows):
    """Insert rows; if the primary key already exists, update the row instead."""
    col_list = ", ".join(cols)
    placeholders = ", ".join(f":{c}" for c in cols)
    updates = ", ".join(f"{c} = excluded.{c}" for c in cols if c != pk)
    sql = (
        f"insert into staging.{table} ({col_list}) values ({placeholders}) "
        f"on conflict ({pk}) do update set {updates}, _loaded_at = now()"
    )
    wh_conn.execute(text(sql), rows)
