"""Migration 017: membership as its own record (slice 267, D1, D2, D9)."""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import (
    EXPECTED_SCHEMA_VERSION,
    migrate,
    migration_files,
    read_schema_version,
)
from store.schema_16 import (
    MEMBER_PROGRAMS,
    PAIRS,
    REGISTERED_AT,
    SCHEMA_SIXTEEN,
    UNNAMED,
    build_schema_16_store,
)

SCHEMA_SEVENTEEN: Final = 17
REBUILT: Final = ("members", "dependency_pairs")

#: ``(name, type, notnull, default, primary key position)`` per column, in order.
MEMBERS_COLUMNS: Final = [
    ("project_id", "TEXT", 0, None, 1),
    ("rules_paths", "TEXT", 1, None, 0),
    ("authorize_allow", "TEXT", 1, None, 0),
    ("authorize_deny", "TEXT", 1, None, 0),
    ("registered_at", "TEXT", 1, None, 0),
    ("updated_at", "TEXT", 1, None, 0),
    ("removed_at", "TEXT", 0, None, 0),
    ("rules_from", "TEXT", 1, "'named'", 0),
    ("wake_command", "TEXT", 0, None, 0),
    ("owner_id", "INTEGER", 0, None, 0),
    ("name", "TEXT", 0, None, 0),
    ("origin", "TEXT", 0, None, 0),
]
PAIR_COLUMNS: Final = [
    ("program_id", "TEXT", 1, None, 1),
    ("provider_id", "TEXT", 1, None, 2),
    ("consumer_id", "TEXT", 1, None, 3),
    ("consumed", "TEXT", 1, None, 0),
    ("registered_at", "TEXT", 1, None, 0),
    ("updated_at", "TEXT", 1, None, 0),
    ("owner_id", "INTEGER", 0, None, 0),
]
TABLE_SQL: Final = {
    "members": """CREATE TABLE members (
        project_id      TEXT PRIMARY KEY,
        rules_paths     TEXT NOT NULL,
        authorize_allow TEXT NOT NULL,
        authorize_deny  TEXT NOT NULL,
        registered_at   TEXT NOT NULL,
        updated_at      TEXT NOT NULL,
        removed_at      TEXT,
        rules_from      TEXT NOT NULL DEFAULT 'named'
                        CHECK (rules_from IN ('named', 'config_default')),
        wake_command    TEXT,
        owner_id        INTEGER REFERENCES owners (owner_id),
        name            TEXT COLLATE NOCASE,
        origin          TEXT
    )""",
    "dependency_pairs": """CREATE TABLE dependency_pairs (
        program_id    TEXT NOT NULL,
        provider_id   TEXT NOT NULL,
        consumer_id   TEXT NOT NULL,
        consumed      TEXT NOT NULL CHECK (consumed IN ('from_source', 'from_release')),
        registered_at TEXT NOT NULL,
        updated_at    TEXT NOT NULL,
        owner_id      INTEGER REFERENCES owners (owner_id),
        PRIMARY KEY (program_id, provider_id, consumer_id),
        FOREIGN KEY (program_id, provider_id)
            REFERENCES memberships (program_id, member_id),
        FOREIGN KEY (program_id, consumer_id)
            REFERENCES memberships (program_id, member_id),
        CHECK (provider_id <> consumer_id)
    )""",
}
#: The named indexes and triggers of each table after the migration.
NAMED_OBJECTS: Final = {
    "members": {
        "members_active_name",
        "members_active_origin",
        "members_name_required",
        "members_owner_required",
    },
    "dependency_pairs": {"dependency_pairs_owner_required"},
    "memberships": {"memberships_by_program", "memberships_owner_required"},
}


@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    path = tmp_path / "old.sqlite3"
    build_schema_16_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as opened:
        opened.execute("PRAGMA foreign_keys=ON")
        yield opened


@pytest.fixture
def migrated(connection: sqlite3.Connection) -> sqlite3.Connection:
    assert migrate(connection) == EXPECTED_SCHEMA_VERSION
    return connection


def _tables(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    return [row[0] for row in rows]


def _counts(connection: sqlite3.Connection) -> dict[str, int]:
    return {
        table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in _tables(connection)
    }


def _pairs(connection: sqlite3.Connection) -> list[tuple[object, ...]]:
    return connection.execute(
        "SELECT * FROM dependency_pairs ORDER BY provider_id, consumer_id"
    ).fetchall()


def _objects(connection: sqlite3.Connection, table: str) -> dict[str, str]:
    """The table's named indexes and triggers, each with its text."""
    rows = connection.execute(
        "SELECT name, sql FROM sqlite_master WHERE tbl_name = ? "
        "AND type IN ('index', 'trigger') AND sql IS NOT NULL",
        (table,),
    ).fetchall()
    return {row[0]: row[1] for row in rows}


def _normalized(statement: str) -> str:
    """Whitespace and the quotes a rename puts around the table's name removed."""
    unquoted = re.sub(r'CREATE TABLE "(\w+)"', r"CREATE TABLE \1", statement)
    return "".join(unquoted.split())


def test_the_fixture_is_a_sound_schema_16_store(
    connection: sqlite3.Connection,
) -> None:
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
    assert read_schema_version(connection) == SCHEMA_SIXTEEN


def test_every_member_has_exactly_the_membership_it_had(
    connection: sqlite3.Connection,
) -> None:
    before = _counts(connection)
    pairs = _pairs(connection)

    migrate(connection)

    rows = connection.execute(
        "SELECT member_id, program_id, added_at, owner_id FROM memberships"
    ).fetchall()
    assert len(rows) == before["members"]
    assert {(row[0], row[1]) for row in rows} == set(MEMBER_PROGRAMS.items())
    assert {row[0]: row[2] for row in rows} == REGISTERED_AT
    assert all(row[3] is not None for row in rows)
    assert _pairs(connection) == pairs
    assert len(pairs) == len(PAIRS)
    after = _counts(connection)
    assert after.pop("memberships") == before["members"]
    # Added by migration 018, empty.
    assert after.pop("said_records") == 0
    # Added by migration 019, empty.
    assert after.pop("view_codes") == 0
    assert after.pop("view_sign_ins") == 0
    # Added by migration 020, empty.
    assert after.pop("session_reports") == 0
    # Added by migration 024, empty.
    assert after.pop("machine_rules") == 0
    # Added by migration 027, empty.
    assert after.pop("cases") == 0
    assert after.pop("mandates") == after.pop("mandate_steps") == 0  # from 031
    # The rebuilds of 025 and 029 give said_records and cases their rows there.
    after["sqlite_sequence"] -= 2
    assert after == before
    assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


@pytest.mark.parametrize(
    ("table", "columns"),
    [("members", MEMBERS_COLUMNS), ("dependency_pairs", PAIR_COLUMNS)],
)
def test_a_rebuilt_table_has_the_columns_of_the_design(
    migrated: sqlite3.Connection,
    table: str,
    columns: list[tuple[str, str, int, str | None, int]],
) -> None:
    found = migrated.execute(f"PRAGMA table_xinfo({table})").fetchall()

    assert [(row[1], row[2], row[3], row[4], row[5]) for row in found] == columns


@pytest.mark.parametrize("table", REBUILT)
def test_a_rebuilt_table_has_the_definition_of_the_design(
    migrated: sqlite3.Connection, table: str
) -> None:
    found = migrated.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
    ).fetchone()[0]

    assert _normalized(found) == _normalized(TABLE_SQL[table])


def test_the_indexes_and_triggers_are_as_before(
    connection: sqlite3.Connection,
) -> None:
    before = {table: _objects(connection, table) for table in REBUILT}

    migrate(connection)

    for table in REBUILT:
        assert _objects(connection, table) == before[table]
        assert set(before[table]) == NAMED_OBJECTS[table]
    assert set(_objects(connection, "memberships")) == NAMED_OBJECTS["memberships"]


def test_a_member_with_no_name_is_copied(migrated: sqlite3.Connection) -> None:
    row = migrated.execute(
        "SELECT name FROM members WHERE project_id = ?", (UNNAMED,)
    ).fetchone()

    assert row == (None,)


def test_a_name_typed_in_another_case_is_found(
    migrated: sqlite3.Connection,
) -> None:
    row = migrated.execute(
        "SELECT project_id FROM members WHERE name = ?", ("LINTER",)
    ).fetchone()

    assert row == ("linter",)


@pytest.mark.parametrize(
    ("statement", "message"),
    [
        (
            "INSERT INTO members (project_id, rules_paths, authorize_allow, "
            "authorize_deny, registered_at, updated_at, owner_id) "
            "VALUES ('new', '[]', '[]', '[]', 'now', 'now', 1)",
            "name is required",
        ),
        (
            "INSERT INTO members (project_id, rules_paths, authorize_allow, "
            "authorize_deny, registered_at, updated_at, name) "
            "VALUES ('new', '[]', '[]', '[]', 'now', 'now', 'new')",
            "members: owner_id is required",
        ),
        (
            "INSERT INTO memberships (member_id, program_id, added_at) "
            "VALUES ('linter', 'trading', 'now')",
            "memberships: owner_id is required",
        ),
        (
            "INSERT INTO dependency_pairs (program_id, provider_id, consumer_id, "
            "consumed, registered_at, updated_at) VALUES ('trading', "
            "'trading-data', 'gone', 'from_source', 'now', 'now')",
            "dependency_pairs: owner_id is required",
        ),
    ],
)
def test_an_insert_with_no_name_or_owner_is_refused(
    migrated: sqlite3.Connection, statement: str, message: str
) -> None:
    with pytest.raises(sqlite3.IntegrityError, match=message):
        migrated.execute(statement)


def test_a_migration_that_fails_partway_leaves_the_store_at_16(
    connection: sqlite3.Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    tables = _tables(connection)
    counts = _counts(connection)
    broken = [
        (version, script + "INSERT INTO no_such_table VALUES (1);\n")
        if version == SCHEMA_SEVENTEEN
        else (version, script)
        for version, script in migration_files()
    ]
    monkeypatch.setattr(migrations, "migration_files", lambda: broken)

    with pytest.raises(sqlite3.OperationalError, match="no_such_table"):
        migrate(connection)

    assert read_schema_version(connection) == SCHEMA_SIXTEEN
    assert _tables(connection) == tables
    assert _counts(connection) == counts
    assert connection.execute(
        "SELECT program_id FROM members WHERE project_id = 'linter'"
    ).fetchone() == ("tools",)
