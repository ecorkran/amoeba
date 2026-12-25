"""Every row of a store, to compare before and after a migration."""

from __future__ import annotations

import sqlite3


def dump_tables(connection: sqlite3.Connection) -> dict[str, list[dict[str, object]]]:
    """Every row of every table but the schema's stamp, by column name."""
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    dump: dict[str, list[dict[str, object]]] = {}
    for (table,) in tables:
        if table == "schema_meta":
            continue
        # The table name comes from the fixture's own schema.
        cursor = connection.execute(f"SELECT * FROM {table} ORDER BY rowid")  # noqa: S608
        columns = [column[0] for column in cursor.description]
        dump[table] = [dict(zip(columns, row, strict=True)) for row in cursor]
    return dump
