"""What a mandate holds, and what a look at the plan moves (slice 325, D1)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_cases, sql_mandates
from amoeba.store.errors import NoActingMachineError, StoreIntegrityError, StoreRowError
from amoeba.store.mandate_ends import end, give_mandate
from amoeba.store.mandate_rows import MandateStop, WordsRead
from amoeba.store.mandate_values import MandateEnd, MandateState, StepPhase
from amoeba.store.mandates import (
    all_mandates,
    carried_by,
    get_mandate,
    given_with,
    mandate_for,
    mandates_not_ended,
    mandates_of_member,
    pass_stop,
    set_closes_at,
    set_lost_at,
    set_read,
    set_steps_left,
)
from amoeba.store.store import Store
from store.case_support import CLOSE_AT, CONVERSATION, OPENED_AT
from store.mandate_support import READ, TERMS, another, given, held, read_back
from store.message_support import seed_members

SOON = OPENED_AT + timedelta(minutes=5)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, "consumer", "provider")
        yield opened


def test_a_mandate_reads_back_whole(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)

    assert mandate.terms == TERMS
    assert (mandate.given_at, mandate.state_changed_at) == (OPENED_AT, OPENED_AT)
    assert (mandate.state, mandate.closes_at) == (MandateState.STANDING, CLOSE_AT)
    assert (mandate.read, mandate.steps_left) == (READ, 9)
    assert (mandate.hold_reason, mandate.hold_detail, mandate.hold_run) == (None,) * 3
    assert (mandate.end_reason, mandate.ended_via, mandate.lost_at) == (None,) * 3


def test_a_mandate_is_found_by_each_of_its_keys(store: Store) -> None:
    second = another(
        initiative=200, conversation_id="conversation-2", said_ids=(20,), stops=()
    )
    with store.write() as transaction:
        first = given(transaction)
        other = given(transaction, second)

        assert carried_by(transaction, CONVERSATION) == first
        assert mandate_for(transaction, "consumer", 200) == other
        assert given_with(transaction, 9) == first
        assert mandates_of_member(transaction, "consumer") == (first, other)
        # The lowest of its records gave it, and the other is only named.
        assert given_with(transaction, 12) is None
        assert get_mandate(transaction, 99) is None
        assert carried_by(transaction, "conversation-3") is None
        assert mandate_for(transaction, "provider", 100) is None
        assert mandates_of_member(transaction, "provider") == ()


def test_an_ended_mandate_is_carried_by_nobody(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        end(transaction, mandate, MandateEnd.FINISHED, SOON)
        ended = read_back(transaction, mandate.mandate_id)

        assert carried_by(transaction, CONVERSATION) is None
        assert mandate_for(transaction, "consumer", 100) is None
        assert mandates_not_ended(transaction) == ()
        assert mandates_of_member(transaction, "consumer") == ()
        assert all_mandates(transaction) == (ended,)
        assert given_with(transaction, 9) == ended


def test_the_one_that_ends_first_is_listed_first(store: Store) -> None:
    second = another(initiative=200, conversation_id="conversation-2", said_ids=(20,))
    with store.write() as transaction:
        first = given(transaction)
        other = given(transaction, second, closes_at=SOON)
        held(transaction, first)

        listed = [mandate.mandate_id for mandate in mandates_not_ended(transaction)]

    assert listed == [other.mandate_id, first.mandate_id]


def test_a_look_moves_what_it_read(store: Store) -> None:
    read = WordsRead("entry-7", 31)
    with store.write() as transaction:
        before = given(transaction)
        number = before.mandate_id
        set_closes_at(transaction, number, CLOSE_AT + timedelta(days=1))
        set_read(transaction, number, read)
        set_steps_left(transaction, number, 4)
        set_lost_at(transaction, number, SOON)

        assert read_back(transaction, number) == replace(
            before,
            closes_at=CLOSE_AT + timedelta(days=1),
            read=read,
            steps_left=4,
            lost_at=SOON,
        )

        set_lost_at(transaction, number, None)
        assert read_back(transaction, number).lost_at is None


@pytest.mark.parametrize(
    ("before", "passed"),
    [
        ("102:design", [True, False, False, False]),
        ("102:tasks", [True, True, False, False]),
        ("102:build", [True, True, True, False]),
        ("101:build", [False, False, False, False]),
    ],
)
def test_a_step_passes_the_stops_it_had_reached(
    store: Store, before: str, passed: list[bool]
) -> None:
    stops = (
        MandateStop(102, StepPhase.DESIGN),
        MandateStop(102, StepPhase.TASKS),
        MandateStop(102, StepPhase.BUILD),
        MandateStop(103, StepPhase.DESIGN),
    )
    with store.write() as transaction:
        mandate = given(transaction, another(stops=stops))
        pass_stop(transaction, mandate, before, SOON)
        found = read_back(transaction, mandate.mandate_id).terms.stops

    assert [stop.passed_at == SOON for stop in found] == passed
    assert [replace(stop, passed_at=None) for stop in found] == list(stops)


def test_a_stop_that_was_passed_keeps_its_time(store: Store) -> None:
    with store.write() as transaction:
        mandate = given(transaction)
        pass_stop(transaction, mandate, "102:design", OPENED_AT)
        again = read_back(transaction, mandate.mandate_id)
        pass_stop(transaction, again, "102:design", SOON)

        found = read_back(transaction, mandate.mandate_id).terms.stops

    assert [stop.passed_at for stop in found] == [OPENED_AT]


def test_one_record_gives_one_mandate(store: Store) -> None:
    same = another(initiative=200, conversation_id="conversation-2")
    with store.write() as transaction:
        given(transaction)

    with pytest.raises(StoreIntegrityError), store.write() as transaction:
        given(transaction, same)


def test_a_store_with_no_caller_takes_no_mandate(tmp_path: Path) -> None:
    with Store.open(tmp_path / "amoeba.sqlite3") as store, store.write() as transaction:
        with pytest.raises(NoActingMachineError, match="mandates"):
            give_mandate(
                transaction,
                TERMS,
                READ,
                first_said=9,
                steps_left=None,
                now=OPENED_AT,
                closes_at=CLOSE_AT,
            )


@pytest.mark.parametrize("column", ["stops", "conditions", "said_ids"])
def test_a_damaged_row_is_an_error_without_the_users_words(
    store: Store, column: str
) -> None:
    with store.write() as transaction:
        number = given(transaction).mandate_id
        transaction.execute(
            f"UPDATE mandates SET {column} = ?",
            ('{"said": 5}',),
        )
        with pytest.raises(StoreRowError, match=f"mandates.{column}"):
            get_mandate(transaction, number)

        transaction.execute("UPDATE mandates SET conditions = 'my words'")
        transaction.execute("UPDATE mandates SET stops = '[]', said_ids = '[1]'")
        with pytest.raises(StoreRowError) as raised:
            get_mandate(transaction, number)

    assert "my words" not in str(raised.value)


@pytest.mark.parametrize(
    ("statement", "index"),
    [
        (sql_mandates.SELECT_CARRIED_BY, "mandates_of_conversation"),
        (sql_mandates.SELECT_FOR_INITIATIVE, "mandates_of_initiative"),
        (sql_mandates.SELECT_OF_MEMBER, "mandates_of_initiative"),
        (sql_mandates.SELECT_GIVEN_WITH, "mandates_first_said"),
        (sql_mandates.SELECT_NOT_ENDED, "mandates_closing"),
        (sql_mandates.SELECT_CLAIMED_STEP, "mandate_steps_claimed"),
        (sql_mandates.END_CLAIMED_STEP, "mandate_steps_claimed"),
        (sql_mandates.SELECT_LAST_STEP, "mandate_steps_of_mandate"),
        (sql_mandates.SELECT_STEPS, "mandate_steps_of_mandate"),
        (sql_mandates.SELECT_LAST_ATTEMPT, "sqlite_autoindex_mandate_steps_1"),
        (sql_cases.SELECT_HOLD_CASE, "cases_holding"),
        (sql_cases.SELECT_WAITING_SINCE, "cases_of_conversation"),
    ],
)
def test_each_statement_searches_its_index(
    store: Store, statement: str, index: str
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", ("x",) * statement.count("?")
            )
        ]

    assert f"INDEX {index} " in f"{' '.join(plan)} ", plan
    assert not any("TEMP B-TREE" in step for step in plan), plan
    assert not any(step in ("SCAN mandates", "SCAN cases") for step in plan), plan
