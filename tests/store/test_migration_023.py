"""Migration 023: the activity indexes, and no row changed (slice 384, D2)."""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.schema_22 import build_schema_22_store, migrate_to_twenty_two
from store.schema_23 import migrate_to_twenty_three
from store.table_dump import dump_tables, without_migration_024

#: Each index: its table, its columns, and the rows it holds when not every one.
INDEXES: Final = {
    "messages_sent": ("messages", "created_at, message_id", None),
    "messages_ended": (
        "messages",
        "state_changed_at, message_id",
        "state IN ('cancelled', 'declined', 'done', 'expired')",
    ),
    "questions_asked": ("questions", "claimed_at, run_id, paused_at", None),
    "questions_closed": (
        "questions",
        "closed_at, run_id, paused_at",
        "state = 'closed'",
    ),
    "answers_recorded": ("answers", "recorded_at", None),
    "answers_of_question": ("answers", "run_id, paused_at", None),
    "releases_reported": ("releases", "reported_at", None),
    "releases_versioned": ("releases", "versioned_at", None),
    "standing_answers_given": ("standing_answers", "given_at", None),
    "wakes_started_order": ("wakes", "started_at, wake_id", None),
    "said_records_written": ("said_records", "written_at", None),
    "session_reports_conversation": (
        "session_reports",
        "conversation_id, report_id",
        None,
    ),
}


@pytest.fixture
def old(tmp_path: Path) -> Generator[sqlite3.Connection, None, None]:
    path = tmp_path / "old.sqlite3"
    build_schema_22_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def _indexes(connection: sqlite3.Connection) -> dict[str, tuple[str, str, str | None]]:
    """Every named index as ``INDEXES`` writes it, read from its own statement."""
    found: dict[str, tuple[str, str, str | None]] = {}
    for name, statement in connection.execute(
        "SELECT name, sql FROM sqlite_master WHERE type = 'index' AND sql IS NOT NULL"
    ):
        match = re.fullmatch(
            r"CREATE (?:UNIQUE )?INDEX \w+ ON (\w+) \((.*?)\)(?: WHERE (.*))?",
            " ".join(str(statement).split()),
        )
        assert match is not None, statement
        found[str(name)] = (match[1], match[2], match[3])
    return found


def test_no_row_changes_and_the_references_hold(old: sqlite3.Connection) -> None:
    before = dump_tables(old)

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    assert without_migration_024(dump_tables(old)) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


def test_it_adds_these_indexes_and_no_other(tmp_path: Path) -> None:
    """Migration 023 alone: 025 rebuilds two of these tables and widens one index."""
    with closing(sqlite3.connect(tmp_path / "a", isolation_level=None)) as connection:
        migrate_to_twenty_two(connection)
        before = _indexes(connection)

    with closing(sqlite3.connect(tmp_path / "b", isolation_level=None)) as connection:
        migrate_to_twenty_three(connection)
        after = _indexes(connection)

    assert {name: after[name] for name in after.keys() - before.keys()} == INDEXES
    assert {name: after[name] for name in before} == before
