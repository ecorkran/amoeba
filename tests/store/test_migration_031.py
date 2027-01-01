"""Migration 031: the mandates and their steps, and ``cases`` rebuilt for the ones that
Amoeba opens about them (slice 325)."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store.case_values import CaseState
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepState,
)
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION, migrate
from store.case_support import case_row, insert_case_row
from store.mandate_support import insert_row, mandate_row, step_row
from store.schema_19 import MEMBER
from store.schema_30 import (
    DELETED_CASE,
    build_schema_30_store,
    migrate_to_thirty,
)
from store.table_dump import dump_tables, without_migration_031

#: What a case of a mandate has that one of a turn has not.
HELD: Final[dict[str, object]] = {
    "entry_point": "mandate",
    "mandate_id": 1,
    "reason": "mandate_held",
}
MOVED_ON: Final[dict[str, object]] = {**HELD, "closed_reason": "moved_on"}


@pytest.fixture
def old(tmp_path: Path) -> Generator[sqlite3.Connection, None, None]:
    path = tmp_path / "old.sqlite3"
    build_schema_30_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        yield connection


@pytest.fixture
def new(old: sqlite3.Connection) -> sqlite3.Connection:
    migrate(old)
    return old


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


def _mandate(
    connection: sqlite3.Connection,
    state: MandateState = MandateState.STANDING,
    changed: dict[str, object] | None = None,
) -> int:
    row = mandate_row(state, **{"member_id": MEMBER, **(changed or {})})
    return insert_row(connection, "mandates", row)


def _step(
    connection: sqlite3.Connection,
    mandate: int,
    state: StepState = StepState.CLAIMED,
    changed: dict[str, object] | None = None,
) -> int:
    row = step_row(mandate, state, **(changed or {}))
    return insert_row(connection, "mandate_steps", row)


# --- the rebuild of cases ---------------------------------------------------------


def test_every_row_is_kept_and_no_case_is_about_a_mandate(
    old: sqlite3.Connection,
) -> None:
    before = dump_tables(old)
    assert before["cases"]

    assert migrate(old) == EXPECTED_SCHEMA_VERSION

    assert without_migration_031(dump_tables(old)) == before
    assert old.execute("PRAGMA foreign_key_check").fetchall() == []


def test_the_columns_are_those_of_before_and_the_mandate(
    old: sqlite3.Connection,
) -> None:
    before = _columns(old, "cases")

    migrate(old)

    assert _columns(old, "cases") == [*before, ("mandate_id", "INTEGER", 0, None, 0)]
    keys = old.execute("PRAGMA foreign_key_list(cases)")
    assert {(row[2], row[3]) for row in keys} == {("owners", "owner_id")}


def test_the_indexes_and_the_trigger_are_carried_word_for_word(
    old: sqlite3.Connection,
) -> None:
    indexes, triggers = _named(old, "cases", "index"), _named(old, "cases", "trigger")
    assert list(triggers) == ["cases_owner_required"]

    migrate(old)

    after = _named(old, "cases", "index")
    assert after.pop("cases_holding") == (
        "CREATE UNIQUE INDEX cases_holding ON cases (mandate_id) "
        "WHERE reason = 'mandate_held' AND state = 'for_pm'"
    )
    assert after == indexes
    assert _named(old, "cases", "trigger") == triggers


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
        migrate_to_thirty(connection)
        before = dump_tables(connection)

        assert migrate(connection) == EXPECTED_SCHEMA_VERSION

        assert without_migration_031(dump_tables(connection)) == before
        assert insert_case_row(connection, case_row(CaseState.JUDGING)) == 1


@pytest.mark.parametrize(
    ("state", "changed"),
    [
        (CaseState.FOR_PM, HELD),
        (CaseState.FOR_PM, {**HELD, "reason": "mandate_ended"}),
        (CaseState.CLOSED, MOVED_ON),
        (CaseState.CLOSED, {**HELD, "closed_reason": "aged"}),
    ],
)
def test_a_case_of_a_mandate_is_accepted(
    new: sqlite3.Connection, state: CaseState, changed: dict[str, object]
) -> None:
    insert_case_row(new, case_row(state, **changed))


@pytest.mark.parametrize(
    ("state", "changed"),
    [
        (CaseState.FOR_PM, {"entry_point": "carrier"}),
        (CaseState.FOR_PM, {**HELD, "mandate_id": None}),
        (CaseState.FOR_PM, {**HELD, "entry_point": "turn_end"}),
        (CaseState.FOR_PM, {**HELD, "reason": "left_to_pm"}),
        (CaseState.FOR_PM, {"mandate_id": 1}),
        (CaseState.FOR_PM, {"reason": "mandate_held"}),
        (CaseState.FOR_PM, {"reason": "mandate_ended"}),
        (CaseState.CLOSED, {**MOVED_ON, "closed_words": "Go on."}),
        (CaseState.CLOSED, {**MOVED_ON, "closed_said": 1}),
        (CaseState.CLOSED, {**MOVED_ON, "closed_via": "page"}),
        (CaseState.CLOSED, {**HELD, "closed_reason": "aged", "closed_words": "Go."}),
    ],
)
def test_each_broken_rule_of_such_a_case_is_refused(
    new: sqlite3.Connection, state: CaseState, changed: dict[str, object]
) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        insert_case_row(new, case_row(state, **changed))


def test_a_mandate_has_one_open_hold(new: sqlite3.Connection) -> None:
    insert_case_row(new, case_row(CaseState.CLOSED, **MOVED_ON))
    insert_case_row(new, case_row(CaseState.FOR_PM, **HELD))
    insert_case_row(
        new, case_row(CaseState.FOR_PM, **{**HELD, "reason": "mandate_ended"})
    )

    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        insert_case_row(new, case_row(CaseState.FOR_PM, **HELD))


# --- the mandates -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("state", "changed"),
    [
        *((state, {}) for state in MandateState),
        *(
            (MandateState.HELD, {"hold_reason": reason.value, "hold_detail": "why"})
            for reason in HoldReason
        ),
        *(
            (
                MandateState.ENDED,
                {
                    "end_reason": end.value,
                    "ended_via": "page" if end is MandateEnd.WITHDRAWN else None,
                },
            )
            for end in MandateEnd
        ),
        # What a hold was about stays when the user lifts it.
        (MandateState.STANDING, {"hold_run": "run-1"}),
        (MandateState.STANDING, {"hold_run": "run-1", "hold_also": '["run-2"]'}),
        # Each is kept until it was seen in another state itself.
        (MandateState.STANDING, {"hold_also": '["run-2"]'}),
    ],
)
def test_each_form_of_a_mandate_is_accepted(
    new: sqlite3.Connection, state: MandateState, changed: dict[str, object]
) -> None:
    _mandate(new, state, changed)


@pytest.mark.parametrize(
    ("state", "changed"),
    [
        (MandateState.STANDING, {"through_phase": "merge"}),
        (MandateState.STANDING, {"work_order": "backwards"}),
        (MandateState.STANDING, {"through_phase": "release"}),
        (MandateState.STANDING, {"given_via": "carrier"}),
        (MandateState.STANDING, {"hold_reason": "stop"}),
        (MandateState.STANDING, {"hold_detail": "why"}),
        (MandateState.STANDING, {"end_reason": "finished"}),
        (MandateState.HELD, {"hold_reason": None}),
        (MandateState.HELD, {"hold_reason": "bored"}),
        (MandateState.HELD, {"end_reason": "finished"}),
        (MandateState.ENDED, {"end_reason": None}),
        (MandateState.ENDED, {"end_reason": "forgotten"}),
        (MandateState.ENDED, {"hold_reason": "stop"}),
        (MandateState.ENDED, {"end_reason": "withdrawn"}),
        (MandateState.ENDED, {"ended_via": "page"}),
        (MandateState.ENDED, {"end_reason": "withdrawn", "ended_via": "carrier"}),
    ],
)
def test_each_broken_rule_of_a_mandate_is_refused(
    new: sqlite3.Connection, state: MandateState, changed: dict[str, object]
) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        _mandate(new, state, changed)


@pytest.mark.parametrize(
    "other",
    [
        # The same initiative in another conversation, then the reverse.
        {"conversation_id": "conversation-2", "first_said": 2},
        {"initiative": 200, "first_said": 2},
        {"conversation_id": "conversation-2", "initiative": 200},
    ],
)
@pytest.mark.parametrize("state", [MandateState.STANDING, MandateState.HELD])
def test_a_second_one_that_has_not_ended_is_refused(
    new: sqlite3.Connection, state: MandateState, other: dict[str, object]
) -> None:
    _mandate(new, state)

    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        _mandate(new, changed=other)


def test_one_that_ended_leaves_its_initiative_and_conversation_free(
    new: sqlite3.Connection,
) -> None:
    _mandate(new, MandateState.ENDED)
    _mandate(new, changed={"first_said": 2})


def test_a_mandate_needs_a_member_and_an_owner(new: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        _mandate(new, changed={"member_id": "nobody"})
    row = mandate_row(MandateState.STANDING, member_id=MEMBER)
    with pytest.raises(sqlite3.IntegrityError, match="mandates: owner_id is required"):
        insert_row(new, "mandates", row, owner="NULL")


# --- their steps ------------------------------------------------------------------


@pytest.mark.parametrize("state", StepState)
def test_a_step_in_each_state_is_accepted(
    new: sqlite3.Connection, state: StepState
) -> None:
    _step(new, _mandate(new), state)


@pytest.mark.parametrize(
    "changed",
    [
        {"phase": "release"},
        {"attempt": 0},
        {"given": 0},
        {"given": 3},
        {"ended_at": "2026-12-31T00:00:00Z"},
    ],
)
def test_each_broken_rule_of_a_step_is_refused(
    new: sqlite3.Connection, changed: dict[str, object]
) -> None:
    mandate = _mandate(new)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        _step(new, mandate, changed=changed)


def test_a_mandate_has_one_claimed_step_and_one_row_for_an_attempt(
    new: sqlite3.Connection,
) -> None:
    mandate = _mandate(new)
    _step(new, mandate, StepState.FAILED)
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        _step(new, mandate, StepState.FAILED)
    _step(new, mandate, changed={"attempt": 2})
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        _step(new, mandate, changed={"attempt": 3})


def test_a_step_needs_a_mandate_and_an_owner(new: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        _step(new, 99)
    row = step_row(_mandate(new), StepState.CLAIMED)
    with pytest.raises(
        sqlite3.IntegrityError, match="mandate_steps: owner_id is required"
    ):
        insert_row(new, "mandate_steps", row, owner="NULL")


def test_a_number_is_never_given_twice(new: sqlite3.Connection) -> None:
    first = _mandate(new)
    new.execute("DELETE FROM mandates")

    assert _mandate(new) == first + 1
