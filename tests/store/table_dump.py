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

#: What migration 025 adds to a table, null in every row it finds.
USER_MESSAGE_COLUMNS: Final = {
    "messages": ("to_session", "to_machine", "question"),
    "deliveries": ("session_id",),
}

#: What migration 030 adds to a table, null in every row it finds.
ANSWER_COLUMNS: Final = {
    "cases": ("needs", "question", "recommendation", "closed_via"),
    "messages": ("case_id", "notice_event"),
}

#: What migration 031 creates.
MANDATE_TABLES: Final = ("mandates", "mandate_steps")


def dump_tables(connection: sqlite3.Connection) -> dict[str, list[dict[str, object]]]:
    """Every row of every table but the schema's stamp, by column name.

    The tables' own rows in ``sqlite_sequence`` come by name: a rebuild may change their
    order, never their value.
    """
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    dump: dict[str, list[dict[str, object]]] = {}
    for (table,) in tables:
        if table == "schema_meta":
            continue
        order = "name" if table == "sqlite_sequence" else "rowid"
        # The table name comes from the fixture's own schema.
        cursor = connection.execute(f"SELECT * FROM {table} ORDER BY {order}")  # noqa: S608
        columns = [column[0] for column in cursor.description]
        dump[table] = [dict(zip(columns, row, strict=True)) for row in cursor]
    return dump


def without_migration_031(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 031 added the mandates, whose tables must be
    empty, and rebuilt ``cases`` for them: its column null in every row."""
    earlier = {table: [dict(row) for row in rows] for table, rows in dump.items()}
    for table in MANDATE_TABLES:
        assert earlier.pop(table) == []
    for case in earlier["cases"]:
        assert case.pop("mandate_id") is None
    return earlier


def without_migration_030(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 030 rebuilt ``cases`` and ``messages`` for
    the answers and the notices: its columns empty in every row, and before the later
    ones."""
    earlier = without_migration_031(dump)
    for table, columns in ANSWER_COLUMNS.items():
        for row in earlier[table]:
            assert [row.pop(column) for column in columns] == [None] * len(columns)
    for case in earlier["cases"]:
        assert case.pop("took_recommendation") == 0
    return earlier


def without_migration_029(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 029 rebuilt ``cases`` and added the orders
    and the check's model, which every case must be without, and before the later
    ones."""
    earlier = without_migration_030(dump)
    for case in earlier["cases"]:
        assert case.pop("orders") == "[]"
        assert case.pop("check_model") is None
    earlier["sqlite_sequence"] = _without_unused(earlier, "cases")
    return earlier


def without_migration_028(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 028 added the look-ups to the cases, which
    must have none, and before the later ones."""
    earlier = without_migration_029(dump)
    for case in earlier["cases"]:
        assert case.pop("look_ups") == "[]"
    return earlier


def without_migration_027(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 027 added the cases, whose table must be
    empty, and the marker of the decisions, which must be 0, and before the later
    ones."""
    earlier = without_migration_028(dump)
    assert earlier.pop("cases") == []
    for marker in earlier["pm_marker"]:
        assert marker.pop("last_seen_decision") == 0
    return earlier


def without_migration_025(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 025: its columns null in every row, and every
    recorded word from a session, and before the later ones. A table the store did not
    have yet is empty."""
    earlier = without_migration_027(dump)
    for table, columns in USER_MESSAGE_COLUMNS.items():
        for row in earlier[table]:
            assert [row.pop(column) for column in columns] == [None] * len(columns)
    for record in earlier["said_records"]:
        assert record.pop("source") == "session"
    earlier["sqlite_sequence"] = _without_unused(earlier, "said_records")
    return earlier


def _without_unused(
    dump: dict[str, list[dict[str, object]]], table: str
) -> list[dict[str, object]]:
    """The rows of ``sqlite_sequence`` less the one at 0 a rebuild gives ``table`` when
    it never held a row."""
    unused = {"name": table, "seq": 0}
    return [row for row in dump["sqlite_sequence"] if row != unused]


def without_migration_024(
    dump: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    """``dump`` as it was before migration 024 added the rules reports, whose table must
    be empty and whose claim column null in every row, and before the later ones."""
    earlier = without_migration_025(dump)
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
    earlier["sqlite_sequence"] = _without_unused(earlier, "answers")
    return earlier
