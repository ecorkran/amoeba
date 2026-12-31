"""Migration 025: messages of the user's, deliveries that name a session, and where
recorded words were typed (slice 386, D2, D4, D5)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import sql_messages
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.schema_19 import EXPIRES, MEMBER, OWNER, STAMP
from store.schema_24 import (
    DELETED_SAID,
    build_schema_24_store,
    migrate_to_twenty_four,
)
from store.table_dump import dump_tables, without_migration_025

#: A row each check accepts: every column it needs, by its kind or source.
REQUEST: Final[dict[str, object]] = {
    "message_id": "ask-new",
    "kind": "request",
    "from_member": MEMBER,
    "to_member": MEMBER,
    "depth": 1,
    "subject": "Add a flag",
    "body": "Please.",
    "state": "open",
    "created_at": STAMP,
    "state_changed_at": STAMP,
    "expires_at": EXPIRES,
}
NOTE: Final[dict[str, object]] = {
    **REQUEST,
    "message_id": "note-new",
    "kind": "note",
    "state": None,
    "expires_at": None,
}
USER: Final[dict[str, object]] = {
    **REQUEST,
    "message_id": "user:9",
    "kind": "user",
    "from_member": None,
    "subject": None,
    "to_session": "session-1",
    "to_machine": "desktop",
    "said_id": 9,
    "said_entry_uuid": "key-9",
}
SESSION_WORDS: Final[dict[str, object]] = {
    "source": "session",
    "session_id": "session-1",
    "entry_uuid": "entry-new",
    "machine": "desktop",
    "directory": "/work/data",
    "text": "yes",
    "text_cut": 0,
    "question_cut": 0,
    "written_at": STAMP,
    "expires_at": EXPIRES,
}
PAGE_WORDS: Final[dict[str, object]] = {
    **SESSION_WORDS,
    "source": "page",
    "session_id": None,
    "machine": None,
    "directory": None,
}


@pytest.fixture
def old(tmp_path: Path) -> Generator[sqlite3.Connection, None, None]:
    path = tmp_path / "old.sqlite3"
    build_schema_24_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def _insert(
    connection: sqlite3.Connection,
    table: str,
    values: dict[str, object],
    owner: str = OWNER,
) -> int | None:
    marks = ", ".join("?" for _ in values)
    return connection.execute(
        f"INSERT INTO {table} ({', '.join(values)}, owner_id) "  # noqa: S608
        f"VALUES ({marks}, {owner})",
        tuple(values.values()),
    ).lastrowid


def test_every_row_is_kept_and_the_new_columns_are_empty(
    old: sqlite3.Connection,
) -> None:
    before = dump_tables(old)
    assert before["messages"] and before["deliveries"] and before["said_records"]

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    assert without_migration_025(dump_tables(old)) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


def test_the_indexes_and_triggers_of_the_rebuilt_tables_are_carried(
    old: sqlite3.Connection,
) -> None:
    def named(table: str) -> set[str]:
        rows = old.execute(
            "SELECT name FROM sqlite_master WHERE tbl_name = ? "
            "AND type IN ('index', 'trigger') AND sql IS NOT NULL",
            (table,),
        )
        return {str(row[0]) for row in rows}

    messages, words = named("messages"), named("said_records")

    migrate(old)

    assert named("messages") == messages | {
        "messages_to_session",
        "messages_user_key",
        "messages_notices",  # from 030
    }
    assert named("said_records") == words
    reference = [row[2:4] for row in old.execute("PRAGMA foreign_key_list(deliveries)")]
    assert ("messages", "message_id") in reference


def test_the_ended_states_are_spelled_as_the_queries_spell_them(
    old: sqlite3.Connection,
) -> None:
    migrate(old)

    statement = old.execute(
        "SELECT sql FROM sqlite_master WHERE name = 'messages_ended'"
    ).fetchone()[0]
    assert str(statement).endswith(f"WHERE {sql_messages.ENDED_MESSAGE}")


def test_the_next_said_number_is_above_every_number_given(
    old: sqlite3.Connection,
) -> None:
    migrate(old)

    assert _insert(old, "said_records", PAGE_WORDS) == DELETED_SAID + 1


def test_the_next_number_is_new_when_every_record_was_deleted(
    old: sqlite3.Connection,
) -> None:
    old.execute("DELETE FROM said_records")

    migrate(old)

    assert _insert(old, "said_records", PAGE_WORDS) == DELETED_SAID + 1


def test_a_store_that_never_held_words_migrates(tmp_path: Path) -> None:
    with closing(sqlite3.connect(tmp_path / "new", isolation_level=None)) as connection:
        migrate_to_twenty_four(connection)
        assert migrate(connection) == EXPECTED_SCHEMA_VERSION
        assert _insert(connection, "said_records", SESSION_WORDS) == 1


@pytest.mark.parametrize(
    ("table", "row"),
    [
        ("messages", REQUEST),
        ("messages", NOTE),
        ("messages", USER),
        ("messages", {**USER, "question": "Now or Friday?"}),
        ("messages", {**USER, "state": "answered", "result": "Done."}),
        ("messages", {**USER, "state": "undelivered"}),
        ("said_records", SESSION_WORDS),
        ("said_records", {**SESSION_WORDS, "project_id": "cf-data"}),
        ("said_records", PAGE_WORDS),
    ],
)
def test_each_form_is_accepted(
    old: sqlite3.Connection, table: str, row: dict[str, object]
) -> None:
    migrate(old)

    _insert(old, table, row)


@pytest.mark.parametrize(
    ("table", "row"),
    [
        ("messages", {**REQUEST, "to_session": "session-1"}),
        ("messages", {**REQUEST, "to_machine": "desktop"}),
        ("messages", {**REQUEST, "question": "Now?"}),
        ("messages", {**REQUEST, "state": "answered"}),
        ("messages", {**REQUEST, "state": "undelivered"}),
        ("messages", {**REQUEST, "from_member": None}),
        ("messages", {**REQUEST, "subject": None}),
        ("messages", {**NOTE, "subject": None}),
        ("messages", {**NOTE, "from_member": None}),
        ("messages", {**NOTE, "to_session": "session-1"}),
        ("messages", {**NOTE, "state": "answered"}),
        ("messages", {**USER, "from_member": MEMBER}),
        ("messages", {**USER, "subject": "A subject"}),
        ("messages", {**USER, "to_program": "trading"}),
        ("messages", {**USER, "parent_id": "ask-1"}),
        ("messages", {**USER, "depth": 2}),
        ("messages", {**USER, "to_member": None}),
        ("messages", {**USER, "to_session": None}),
        ("messages", {**USER, "to_machine": None}),
        ("messages", {**USER, "expires_at": None}),
        ("messages", {**USER, "said_id": None}),
        ("messages", {**USER, "said_entry_uuid": None}),
        ("messages", {**USER, "state": None}),
        ("messages", {**USER, "state": "accepted"}),
        ("messages", {**USER, "state": "done"}),
        ("said_records", {**PAGE_WORDS, "machine": "desktop"}),
        ("said_records", {**PAGE_WORDS, "session_id": "session-1"}),
        ("said_records", {**PAGE_WORDS, "directory": "/work"}),
        ("said_records", {**PAGE_WORDS, "project_id": "cf-data"}),
        ("said_records", {**SESSION_WORDS, "machine": None}),
        ("said_records", {**SESSION_WORDS, "session_id": None}),
        ("said_records", {**SESSION_WORDS, "directory": None}),
        ("said_records", {**SESSION_WORDS, "source": "dialog"}),
    ],
)
def test_each_broken_rule_is_refused(
    old: sqlite3.Connection, table: str, row: dict[str, object]
) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        _insert(old, table, row)


@pytest.mark.parametrize(
    ("table", "row"), [("messages", USER), ("said_records", PAGE_WORDS)]
)
def test_a_row_with_no_owner_is_refused(
    old: sqlite3.Connection, table: str, row: dict[str, object]
) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match=f"{table}: owner_id is required"):
        _insert(old, table, row, owner="NULL")


def test_a_key_is_one_message_of_the_users_and_any_number_of_requests(
    old: sqlite3.Connection,
) -> None:
    migrate(old)
    _insert(old, "messages", USER)

    for request in ("ask-a", "ask-b"):
        named = {"message_id": request, "said_id": 9, "said_entry_uuid": "key-9"}
        _insert(old, "messages", {**REQUEST, **named})
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        _insert(old, "messages", {**USER, "message_id": "user:10", "said_id": 10})
