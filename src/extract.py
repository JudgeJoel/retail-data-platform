from sqlalchemy import text


def count_future(src_conn, table, until):
    """Rows whose updated_at is later than the run start (bad or future-dated data)."""
    return src_conn.execute(
        text(f"select count(*) from shop.{table} where updated_at > :until"),
        {"until": until},
    ).scalar()


def read_chunks(src_conn, table, cols, chunk_size, since=None, until=None, incremental=False):
    """Yield lists of row dicts, chunk_size at a time, streamed from the source."""
    col_list = ", ".join(cols)
    sql = f"select {col_list} from shop.{table}"
    params = {}
    if incremental:
        conditions = ["updated_at <= :until"]
        params["until"] = until
        if since is not None:
            conditions.append("updated_at >= :since")
            params["since"] = since
        sql += " where " + " and ".join(conditions)
    sql += " order by updated_at"

    result = src_conn.execute(
        text(sql), params, execution_options={"stream_results": True}
    )
    for part in result.mappings().partitions(chunk_size):
        yield [dict(r) for r in part]
