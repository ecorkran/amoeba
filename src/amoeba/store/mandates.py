"""The mandates: each time the user told a session to carry on with an initiative
(slice 325, D1).

This module reads them and moves what a look at the plan changes. Whether one stands,
is held or has ended is changed by ``mandate_ends`` alone, and its steps are in
``mandate_steps``.

Nothing here reads a clock or the config.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_mandates
from amoeba.store.mandate_rows import (
    Mandate,
    MandateTerms,
    WordsRead,
    encode_stops,
    mandate_from_row,
    step_name,
)
from amoeba.store.mandate_values import StepPhase
from amoeba.store.row_values import (
    encode_integer_list,
    encode_string_list,
    encode_timestamp,
    integer,
)

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


def get_mandate(transaction: Transaction, mandate_id: int) -> Mandate | None:
    """The mandate with this number."""
    return _one(transaction, sql_mandates.SELECT_MANDATE, (mandate_id,))


def carried_by(transaction: Transaction, conversation_id: str) -> Mandate | None:
    """The mandate the conversation carries: the one of its that has not ended."""
    return _one(transaction, sql_mandates.SELECT_CARRIED_BY, (conversation_id,))


def mandate_for(
    transaction: Transaction, member_id: str, initiative: int
) -> Mandate | None:
    """The mandate for this initiative of the member that has not ended."""
    parameters = (member_id, initiative)
    return _one(transaction, sql_mandates.SELECT_FOR_INITIATIVE, parameters)


def given_with(transaction: Transaction, first_said: int) -> Mandate | None:
    """The mandate that this record of the user's gave, ended or not. A record that was
    only named beside the one that gave it is not found."""
    return _one(transaction, sql_mandates.SELECT_GIVEN_WITH, (first_said,))


def mandates_not_ended(transaction: Transaction) -> tuple[Mandate, ...]:
    """Every mandate that stands or is held: the one whose
    time ends first comes first."""
    return _all(transaction, sql_mandates.SELECT_NOT_ENDED, ())


def all_mandates(transaction: Transaction) -> tuple[Mandate, ...]:
    """Every mandate, the ended ones too, by number."""
    return _all(transaction, sql_mandates.SELECT_MANDATES, ())


def mandates_of_member(transaction: Transaction, member_id: str) -> tuple[Mandate, ...]:
    """The member's mandates that have not ended."""
    return _all(transaction, sql_mandates.SELECT_OF_MEMBER, (member_id,))


def set_closes_at(
    transaction: Transaction, mandate_id: int, closes_at: datetime
) -> None:
    """Move when the mandate ends by age."""
    parameters = (encode_timestamp(closes_at), mandate_id)
    transaction.execute(sql_mandates.SET_CLOSES_AT, parameters)


def set_read(transaction: Transaction, mandate_id: int, read: WordsRead) -> None:
    """Record which of the user's words were read."""
    parameters = (read.entry, read.page_said, mandate_id)
    transaction.execute(sql_mandates.SET_READ, parameters)


def set_steps_left(transaction: Transaction, mandate_id: int, count: int) -> None:
    """Record how many steps a look at the plan found left."""
    transaction.execute(sql_mandates.SET_STEPS_LEFT, (count, mandate_id))


def forget_hold_run(transaction: Transaction, mandate_id: int) -> None:
    """Let the run of the last hold hold the mandate again, since it went on. Those
    named beside it did not, so they are kept."""
    transaction.execute(sql_mandates.FORGET_HOLD_RUN, (mandate_id,))


def set_hold_also(
    transaction: Transaction, mandate_id: int, runs: tuple[str, ...]
) -> None:
    """Keep only these of the other runs that the questions about runs named."""
    parameters = (encode_string_list(runs), mandate_id)
    transaction.execute(sql_mandates.SET_HOLD_ALSO, parameters)


def set_lost_at(
    transaction: Transaction, mandate_id: int, lost_at: datetime | None
) -> None:
    """Record since when nothing was seen of the session that carries the mandate,
    or that it is there."""
    stamp = None if lost_at is None else encode_timestamp(lost_at)
    transaction.execute(sql_mandates.SET_LOST_AT, (stamp, mandate_id))


def pass_stop(
    transaction: Transaction, mandate: Mandate, before: str, now: datetime
) -> None:
    """Mark as passed every stop that the step ``before``, as ``step_name`` writes it,
    had reached: the slice's stops at that phase and at the phases before it."""
    phases = tuple(StepPhase)
    stops = tuple(
        replace(stop, passed_at=now)
        if stop.passed_at is None
        and before
        in {
            step_name(stop.slice, phase) for phase in phases[phases.index(stop.phase) :]
        }
        else stop
        for stop in mandate.terms.stops
    )
    parameters = (encode_stops(stops), mandate.mandate_id)
    transaction.execute(sql_mandates.SET_STOPS, parameters)


def insert_mandate(  # noqa: PLR0913 - the terms, their record, what was read, two times
    transaction: Transaction,
    terms: MandateTerms,
    read: WordsRead,
    *,
    first_said: int,
    steps_left: int | None,
    now: datetime,
    closes_at: datetime,
) -> int:
    """The number of a new mandate that stands. ``mandate_ends.give_mandate`` alone
    calls this."""
    # Asked for first, so a store with no caller names this table.
    owner_id = transaction.owner_for("mandates")
    stamp = encode_timestamp(now)
    cursor = transaction.execute(
        sql_mandates.INSERT_MANDATE,
        (
            terms.member_id,
            terms.initiative,
            terms.directory,
            terms.machine,
            terms.conversation_id,
            terms.order.value,
            terms.through.value,
            terms.last_slice,
            encode_stops(terms.stops),
            encode_string_list(terms.conditions),
            encode_integer_list(terms.said_ids),
            first_said,
            terms.words,
            terms.given_via.value,
            stamp,
            stamp,
            encode_timestamp(closes_at),
            read.entry,
            read.page_said,
            steps_left,
            owner_id,
        ),
    )
    return integer(cursor.lastrowid, "mandates.mandate_id")


def _one(
    transaction: Transaction, statement: str, parameters: tuple[object, ...]
) -> Mandate | None:
    row = transaction.execute(statement, parameters).fetchone()
    return None if row is None else mandate_from_row(row)


def _all(
    transaction: Transaction, statement: str, parameters: tuple[object, ...]
) -> tuple[Mandate, ...]:
    rows = transaction.execute(statement, parameters).fetchall()
    return tuple(mandate_from_row(row) for row in rows)
