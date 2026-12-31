"""Migration 030: ``cases`` rebuilt for the answers and dismissals, and ``messages`` for
the notices to one session (slice 324, D3, D4, D7)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest
from store_open import open_local_store

from amoeba.store.case_values import CaseNeeds, CaseState
from amoeba.store.cases import get_case
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from amoeba.store.vocabulary import Door, NoticeEvent
from store.case_support import OPENED_AT, case_row, insert_case_row
from store.schema_19 import MEMBER, OWNER, STAMP
from store.schema_29 import (
    DELETED_CASE,
    ORDERING_CASE,
    build_schema_29_store,
    migrate_to_twenty_nine,
)
from store.table_dump import dump_tables, without_migration_030

NEW_CASE_COLUMNS: Final = [
    ("needs", "TEXT", 0, None, 0),
    ("question", "TEXT", 0, None, 0),
    ("recommendation", "TEXT", 0, None, 0),
    ("closed_via", "TEXT", 0, None, 0),
    ("took_recommendation", "INTEGER", 1, "0", 0),
    # Migration 031's, which runs with it here.
    ("mandate_id", "INTEGER", 0, None, 0),
]
NEW_MESSAGE_COLUMNS: Final = [
    ("case_id", "INTEGER", 0, None, 0),
    ("notice_event", "TEXT", 0, None, 0),
]
NEW_INDEXES: Final = {
    "cases": {
        "cases_of_conversation": "ON cases (conversation_id, case_id)",
    },
    "messages": {
        "messages_notices": "ON messages (to_session, created_at) "
        "WHERE kind = 'notice'",
    },
}
#: What each way a case closes adds to a closed row.
HE_WROTE: Final[dict[str, object]] = {
    "closed_reason": "he_wrote",
    "closed_said": 7,
    "closed_words": "yes",
}
FROM_THE_PAGE: Final[dict[str, object]] = {
    "closed_reason": "answered",
    "closed_said": 7,
    "closed_words": "Friday.",
    "closed_via": "page",
}
FROM_A_TERMINAL: Final[dict[str, object]] = {
    "closed_reason": "answered",
    "closed_words": "Friday.",
    "closed_via": "cli",
}
DISMISSED: Final[dict[str, object]] = {
    "closed_reason": "dismissed",
    "closed_via": "mcp",
}
NOTICE: Final[dict[str, object]] = {
    "message_id": "case:4:aged",
    "kind": "notice",
    "to_member": MEMBER,
    "depth": 1,
    "body": "",
    "created_at": STAMP,
    "state_changed_at": STAMP,
    "to_session": "session-1",
    "to_machine": "desktop",
    "question": "Now or Friday?",
    "case_id": 4,
    "notice_event": "aged",
}
USER: Final[dict[str, object]] = {
    **NOTICE,
    "message_id": "user:99",
    "kind": "user",
    "state": "open",
    "expires_at": STAMP,
    "said_id": 99,
    "said_entry_uuid": "key-99",
    "notice_event": None,
}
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
    "expires_at": STAMP,
}
NOTE: Final[dict[str, object]] = {
    **REQUEST,
    "message_id": "note-new",
    "kind": "note",
    "state": None,
    "expires_at": None,
}


@pytest.fixture
def path(tmp_path: Path) -> Path:
    path = tmp_path / "old.sqlite3"
    build_schema_29_store(path)
    return path


@pytest.fixture
def old(path: Path) -> Generator[sqlite3.Connection, None, None]:
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


def _named(connection: sqlite3.Connection, table: str, kind: str) -> dict[str, str]:
    """The indexes or triggers of ``table``, with their SQL on one line."""
    rows = connection.execute(
        "SELECT name, sql FROM sqlite_master WHERE tbl_name = ? AND type = ? "
        "AND sql IS NOT NULL ORDER BY rowid",
        (table, kind),
    )
    return {str(name): " ".join(str(sql).split()) for name, sql in rows}


def _columns(connection: sqlite3.Connection, table: str) -> list[tuple[object, ...]]:
    """Name, type, not null, default and primary key, in order."""
    return [row[1:] for row in connection.execute(f"PRAGMA table_info({table})")]


def _insert_message(
    connection: sqlite3.Connection, row: dict[str, object], owner: str = OWNER
) -> None:
    marks = ", ".join("?" for _ in row)
    connection.execute(
        f"INSERT INTO messages ({', '.join(row)}, owner_id) "  # noqa: S608
        f"VALUES ({marks}, {owner})",
        tuple(row.values()),
    )


def test_every_row_is_kept_and_no_case_was_answered(old: sqlite3.Connection) -> None:
    before = dump_tables(old)
    assert before["cases"] and before["messages"] and before["deliveries"]

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    assert without_migration_030(dump_tables(old)) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


@pytest.mark.parametrize(
    ("table", "added", "references"),
    [
        ("cases", NEW_CASE_COLUMNS, {("owners", "owner_id")}),
        (
            "messages",
            NEW_MESSAGE_COLUMNS,
            {
                ("owners", "owner_id"),
                ("members", "from_member"),
                ("members", "to_member"),
                ("programs", "to_program"),
            },
        ),
    ],
)
def test_the_columns_are_those_of_before_and_the_new_ones(
    old: sqlite3.Connection,
    table: str,
    added: list[tuple[object, ...]],
    references: set[tuple[str, str]],
) -> None:
    before = _columns(old, table)

    migrate(old)

    assert _columns(old, table) == [*before, *added]
    keys = old.execute(f"PRAGMA foreign_key_list({table})")
    assert {(row[2], row[3]) for row in keys} == references


@pytest.mark.parametrize("table", ["cases", "messages"])
def test_the_indexes_and_the_trigger_are_carried_word_for_word(
    old: sqlite3.Connection, table: str
) -> None:
    indexes, triggers = _named(old, table, "index"), _named(old, table, "trigger")
    assert list(triggers) == [f"{table}_owner_required"]

    migrate(old)

    after = _named(old, table, "index")
    after.pop("cases_holding", None)  # migration 031's
    added = {name: after.pop(name) for name in NEW_INDEXES[table]}
    assert after == indexes
    assert added == {
        name: f"CREATE INDEX {name} {rest}" for name, rest in NEW_INDEXES[table].items()
    }
    assert _named(old, table, "trigger") == triggers


def test_a_delivery_still_references_its_message(old: sqlite3.Connection) -> None:
    migrate(old)

    keys = [row[2:4] for row in old.execute("PRAGMA foreign_key_list(deliveries)")]
    assert ("messages", "message_id") in keys


@pytest.mark.parametrize("emptied", [False, True])
def test_the_next_case_number_is_above_every_number_given(
    old: sqlite3.Connection, emptied: bool
) -> None:
    if emptied:
        old.execute("DELETE FROM cases")

    migrate(old)

    assert insert_case_row(old, case_row(CaseState.JUDGING)) == DELETED_CASE + 1


def test_a_store_that_never_held_a_case_migrates(tmp_path: Path) -> None:
    with closing(sqlite3.connect(tmp_path / "new", isolation_level=None)) as connection:
        migrate_to_twenty_nine(connection)
        before = dump_tables(connection)

        assert migrate(connection) == EXPECTED_SCHEMA_VERSION

        assert without_migration_030(dump_tables(connection)) == before
        assert insert_case_row(connection, case_row(CaseState.JUDGING)) == 1


@pytest.mark.parametrize(
    "changed",
    [
        HE_WROTE,
        {**HE_WROTE, "closed_via": "page"},
        FROM_THE_PAGE,
        {**FROM_THE_PAGE, "took_recommendation": 1},
        FROM_A_TERMINAL,
        {**FROM_A_TERMINAL, "closed_via": "mcp"},
        DISMISSED,
        {**DISMISSED, "closed_via": "page", "closed_words": "Not needed."},
        {"needs": "decision", "question": "A or B?", "recommendation": "A."},
        *({"needs": needs.value} for needs in CaseNeeds),
    ],
)
def test_each_way_to_close_is_accepted(
    old: sqlite3.Connection, changed: dict[str, object]
) -> None:
    migrate(old)

    insert_case_row(old, case_row(CaseState.CLOSED, **changed))


@pytest.mark.parametrize(
    "changed",
    [
        {"closed_reason": "forgotten"},
        {"needs": "sleep"},
        {"question": "A or B?"},
        {"recommendation": "A."},
        {"closed_said": 7},
        {"closed_words": "yes"},
        {"closed_via": "page"},
        {"took_recommendation": 1},
        {**HE_WROTE, "closed_via": "cli"},
        {**HE_WROTE, "took_recommendation": 1},
        {**FROM_THE_PAGE, "closed_said": None},
        {**FROM_THE_PAGE, "closed_via": None},
        {**FROM_THE_PAGE, "closed_words": None},
        {**FROM_THE_PAGE, "took_recommendation": 2},
        {**FROM_A_TERMINAL, "closed_said": 7},
        {**FROM_A_TERMINAL, "closed_words": None},
        {**FROM_A_TERMINAL, "closed_via": "carrier"},
        {**FROM_A_TERMINAL, "took_recommendation": 1},
        {**DISMISSED, "closed_via": None},
        {**DISMISSED, "closed_said": 7},
        {**DISMISSED, "took_recommendation": 1},
    ],
)
def test_each_broken_rule_of_a_closing_is_refused(
    old: sqlite3.Connection, changed: dict[str, object]
) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        insert_case_row(old, case_row(CaseState.CLOSED, **changed))


@pytest.mark.parametrize(
    "changed",
    [{"closed_words": "yes"}, {"closed_via": "page"}, {"closed_said": 7}],
)
def test_an_open_case_has_nothing_of_a_closing(
    old: sqlite3.Connection, changed: dict[str, object]
) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        insert_case_row(old, case_row(CaseState.FOR_PM, **changed))


@pytest.mark.parametrize(
    "row",
    [
        NOTICE,
        {**NOTICE, "notice_event": "answered", "body": "Friday."},
        USER,
        {**USER, "case_id": None},
        REQUEST,
        NOTE,
    ],
)
def test_each_form_of_a_message_is_accepted(
    old: sqlite3.Connection, row: dict[str, object]
) -> None:
    migrate(old)

    _insert_message(old, row)


@pytest.mark.parametrize(
    "row",
    [
        {**NOTICE, "from_member": MEMBER},
        {**NOTICE, "subject": "A subject"},
        {**NOTICE, "to_program": "trading"},
        {**NOTICE, "parent_id": "ask-1"},
        {**NOTICE, "depth": 2},
        {**NOTICE, "to_member": None},
        {**NOTICE, "to_session": None},
        {**NOTICE, "to_machine": None},
        {**NOTICE, "state": "open"},
        {**NOTICE, "expires_at": STAMP},
        {**NOTICE, "said_id": 9},
        {**NOTICE, "said_entry_uuid": "key-9"},
        {**NOTICE, "question": None},
        {**NOTICE, "case_id": None},
        {**NOTICE, "notice_event": None},
        {**NOTICE, "notice_event": "dismissed"},
        {**USER, "notice_event": "answered"},
        {**REQUEST, "case_id": 4},
        {**REQUEST, "notice_event": "aged"},
        {**NOTE, "case_id": 4},
        {**NOTE, "notice_event": "aged"},
    ],
)
def test_each_broken_form_of_a_message_is_refused(
    old: sqlite3.Connection, row: dict[str, object]
) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        _insert_message(old, row)


def test_a_notice_with_no_owner_is_refused(old: sqlite3.Connection) -> None:
    migrate(old)

    with pytest.raises(sqlite3.IntegrityError, match="messages: owner_id is required"):
        _insert_message(old, NOTICE, owner="NULL")


def test_the_lists_are_the_enums() -> None:
    """The rows above name them as text, so a value left out here is seen."""
    assert {NOTICE["notice_event"], "answered"} == set(NoticeEvent)
    assert {FROM_THE_PAGE["closed_via"], "cli", "mcp"} == set(Door)


def test_an_old_case_is_read_with_nothing_of_the_new(path: Path) -> None:
    with open_local_store(path) as store, store.read() as transaction:
        case = get_case(transaction, ORDERING_CASE, OPENED_AT)
    assert case is not None
    assert (case.needs, case.question, case.recommendation) == (None, None, None)
    assert (case.closed_via, case.took_recommendation) == (None, False)
    assert case.check_model == "opus"
