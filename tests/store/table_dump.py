"""Every row of a store, to compare before and after a migration.

A test of one migration migrates to the latest schema, so the ``without_migration_*``
functions take what later migrations add back out, and check that it was empty.
"""

from __future__ import annotations

import sqlite3
from typing import Final

#: What migration 022 adds to ``machines``, null in every row it finds.
REPORT_CLAIM_COLUMNS: Final = (
    "report_claim_id",
    "report_claimed_at",
    "report_problem",
)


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


def without_migration_024(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 024 added the rules reports, whose table must
    be empty and whose claim column null in every row."""
    earlier = {table: [dict(row) for row in rows] for table, rows in dump.items()}
    assert earlier.pop("machine_rules") == []
    for machine in earlier["machines"]:
        assert machine.pop("rules_claim_id") is None
    return earlier


def without_migration_022(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 022 rebuilt ``answers`` and added the report
    columns, and before the later ones."""
    earlier = without_migration_024(dump)
    for machine in earlier["machines"]:
        assert [machine.pop(column) for column in REPORT_CLAIM_COLUMNS] == [None] * 3
    # The rebuild gives ``answers`` its row in sqlite_sequence, at 0 with no answer.
    earlier["sqlite_sequence"] = [
        row
        for row in earlier["sqlite_sequence"]
        if row != {"name": "answers", "seq": 0}
    ]
    return earlier
