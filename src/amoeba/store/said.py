"""The record of the user's words: what a user typed or chose in a session (271, D5) or
on Amoeba's page (386, D5).

A record of the page's names no conversation. It is found through what it was written
for: the case it answered, or the message to a session (324, D6).

A record is written once and never changed. It ends by expiry: ``delete_expired_said``
removes it, and every read here treats a row past its time as not there.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from amoeba.store import sql_said
from amoeba.store.machines import acting_machine_name
from amoeba.store.row_values import (
    decode_timestamp,
    encode_string_list,
    encode_timestamp,
    integer,
    optional_integer,
    optional_text,
    text,
)
from amoeba.store.vocabulary import SaidSource

if TYPE_CHECKING:
    from amoeba.store.store import Transaction


@dataclass(frozen=True)
class NewSaid:
    """One entry of the user's, before it has a number."""

    session_id: str
    entry_uuid: str
    #: ``None`` for a directory in no project.
    project_id: str | None
    directory: str
    text: str
    text_cut: bool
    #: The agent's text before the words; ``None`` when there was none.
    question: str | None
    question_cut: bool


@dataclass(frozen=True)
class SaidRecord:
    """A stored record: every column but the owner."""

    id: int
    #: The conversation, the machine and the directory: ``None`` for words typed on
    #: the page, which were typed in none.
    session_id: str | None
    #: The transcript entry's, or the page's key for the words typed there.
    entry_uuid: str
    #: The machine's name when written; not a reference.
    machine: str | None
    project_id: str | None
    directory: str | None
    text: str
    text_cut: bool
    question: str | None
    question_cut: bool
    written_at: datetime
    expires_at: datetime
    source: SaidSource


@dataclass(frozen=True)
class PageWords:
    """What the user wrote on the page to one conversation."""

    record: SaidRecord
    #: The case it answers; ``None`` for a message to the session.
    case_id: int | None


def record_said(
    transaction: Transaction, new: NewSaid, *, now: datetime, expires_at: datetime
) -> int:
    """The number of the record of ``new``'s session and entry, inserting it when
    there is none. It looks first, so a repeat uses no number."""
    found = transaction.execute(
        sql_said.SELECT_NUMBER_OF_ENTRY, (new.session_id, new.entry_uuid)
    ).fetchone()
    if found is not None:
        return integer(found[0], "said_records.id")
    # Asked for first, so a store with no caller names this table.
    owner_id = transaction.owner_for("said_records")
    cursor = transaction.execute(
        sql_said.INSERT_SAID,
        (
            new.session_id,
            new.entry_uuid,
            acting_machine_name(transaction),
            new.project_id,
            new.directory,
            new.text,
            int(new.text_cut),
            new.question,
            int(new.question_cut),
            encode_timestamp(now),
            encode_timestamp(expires_at),
            owner_id,
        ),
    )
    return integer(cursor.lastrowid, "said_records.id")


def record_page_words(  # noqa: PLR0913 - one for each column the page's words have
    transaction: Transaction,
    text: str,
    question: str | None,
    key: str,
    *,
    now: datetime,
    expires_at: datetime,
) -> int:
    """The number of a new record of words typed on the page (386, D5). ``key`` is the
    page's, and proves which record a message names, as an entry's ``uuid`` does."""
    cursor = transaction.execute(
        sql_said.INSERT_PAGE_WORDS,
        (
            key,
            text,
            question,
            encode_timestamp(now),
            encode_timestamp(expires_at),
            transaction.owner_for("said_records"),
        ),
    )
    return integer(cursor.lastrowid, "said_records.id")


def delete_expired_said(transaction: Transaction, now: datetime) -> None:
    """Delete every record whose keep time has ended."""
    transaction.execute(sql_said.DELETE_EXPIRED_SAID, (encode_timestamp(now),))


def get_said(transaction: Transaction, number: int, now: datetime) -> SaidRecord | None:
    """The record with ``number``, unless there is none or it has expired."""
    row = transaction.execute(
        sql_said.SELECT_SAID, (number, encode_timestamp(now))
    ).fetchone()
    return None if row is None else _record(row)


def said_of_session(
    transaction: Transaction, session_id: str, now: datetime, limit: int
) -> list[SaidRecord]:
    """The session's records, newest first, at most ``limit``."""
    rows = transaction.execute(
        sql_said.SELECT_SAID_OF_SESSION,
        (session_id, encode_timestamp(now), limit),
    ).fetchall()
    return [_record(row) for row in rows]


def newest_entry_up_to(
    transaction: Transaction, session_id: str, number: int, now: datetime
) -> str | None:
    """The transcript entry of the session's newest record that is no newer than the
    record ``number``."""
    row = transaction.execute(
        sql_said.SELECT_ENTRY_UP_TO, (session_id, number, encode_timestamp(now))
    ).fetchone()
    return None if row is None else text(row[0], "said_records.entry_uuid")


def first_said_since(
    transaction: Transaction,
    session_id: str,
    since: datetime,
    seen_entries: tuple[str, ...],
    now: datetime,
) -> SaidRecord | None:
    """The first record of the session written at or after ``since`` whose entry is not
    one of ``seen_entries`` (320, D5)."""
    row = transaction.execute(
        sql_said.SELECT_FIRST_SAID_SINCE,
        (
            session_id,
            encode_timestamp(since),
            encode_timestamp(now),
            encode_string_list(seen_entries),
        ),
    ).fetchone()
    return None if row is None else _record(row)


def said_of_reported_conversations(
    transaction: Transaction, session_id: str, now: datetime, limit: int
) -> tuple[SaidRecord, ...]:
    """The records of every conversation any kept report of ``session_id`` names,
    newest first, at most ``limit`` (382, D1). ``session_id`` is Amoeba's own, which a
    record does not hold: a record's is the conversation's."""
    rows = transaction.execute(
        sql_said.SELECT_SAID_OF_REPORTED_CONVERSATIONS,
        (session_id, encode_timestamp(now), limit),
    ).fetchall()
    return tuple(_record(row) for row in rows)


def said_at_place(
    transaction: Transaction,
    machine: str,
    project_id: str,
    now: datetime,
    limit: int,
) -> list[SaidRecord]:
    """The records written from ``project_id`` on ``machine``, newest first."""
    rows = transaction.execute(
        sql_said.SELECT_SAID_AT_PLACE,
        (machine, project_id, encode_timestamp(now), limit),
    ).fetchall()
    return [_record(row) for row in rows]


def page_words_of(
    transaction: Transaction,
    conversation_id: str,
    session_id: str | None,
    now: datetime,
    limit: int,
) -> tuple[tuple[PageWords, ...], bool]:
    """What the user wrote on the page to the conversation and to ``session_id``, the
    session that is in it now: the newest first, at most ``limit``, and whether there
    are more."""
    rows = transaction.execute(
        sql_said.SELECT_PAGE_WORDS,
        (conversation_id, session_id, encode_timestamp(now), limit + 1),
    ).fetchall()
    found = tuple(
        PageWords(_record(row), optional_integer(row[13], "cases.case_id"))
        for row in rows[:limit]
    )
    return found, len(rows) > limit


def page_words_since(
    transaction: Transaction,
    conversation_id: str,
    session_id: str | None,
    since: datetime,
    now: datetime,
) -> bool:
    """Whether the user wrote on the page to the conversation, or to its session, at or
    after ``since``."""
    newest, _ = page_words_of(transaction, conversation_id, session_id, now, 1)
    return any(words.record.written_at >= since for words in newest)


def answers_a_case(transaction: Transaction, number: int, conversation_id: str) -> bool:
    """Whether the record is the user's answer on the page to a case of the
    conversation."""
    row = transaction.execute(
        sql_said.SELECT_ANSWERS_A_CASE, (conversation_id, number)
    ).fetchone()
    return bool(integer(row[0], "answers a case"))


def answer_before(
    transaction: Transaction, conversation_id: str, case_id: int
) -> int | None:
    """The number of the user's answer on the page to the case with the next lower
    number in the conversation; ``None`` when that case has no such answer."""
    row = transaction.execute(
        sql_said.SELECT_ANSWER_BEFORE, (conversation_id, case_id)
    ).fetchone()
    return None if row is None else integer(row[0], "cases.closed_said")


def highest_said_number(transaction: Transaction) -> int:
    """The highest number ever given; 0 when none was."""
    row = transaction.execute(sql_said.SELECT_HIGHEST_SAID).fetchone()
    return 0 if row is None else integer(row[0], "sqlite_sequence.seq")


def _record(row: tuple[object, ...]) -> SaidRecord:
    return SaidRecord(
        id=integer(row[0], "said_records.id"),
        session_id=optional_text(row[1], "said_records.session_id"),
        entry_uuid=text(row[2], "said_records.entry_uuid"),
        machine=optional_text(row[3], "said_records.machine"),
        project_id=optional_text(row[4], "said_records.project_id"),
        directory=optional_text(row[5], "said_records.directory"),
        text=text(row[6], "said_records.text"),
        text_cut=bool(integer(row[7], "said_records.text_cut")),
        question=optional_text(row[8], "said_records.question"),
        question_cut=bool(integer(row[9], "said_records.question_cut")),
        written_at=decode_timestamp(row[10], "said_records.written_at"),
        expires_at=decode_timestamp(row[11], "said_records.expires_at"),
        source=SaidSource(text(row[12], "said_records.source")),
    )
