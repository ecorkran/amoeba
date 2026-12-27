"""The store of the user's words (slice 271, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.errors import NoActingMachineError
from amoeba.store.machines import LOCAL_MACHINE_NAME, the_owner
from amoeba.store.said import (
    NewSaid,
    delete_expired_said,
    get_said,
    highest_said_number,
    record_page_words,
    record_said,
    said_at_place,
    said_of_session,
)
from amoeba.store.store import Store
from amoeba.store.vocabulary import SaidSource

NOW = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)
LATER = NOW + timedelta(days=30)
SESSION = "session-1"
PROJECT = "project-1"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _new(
    entry_uuid: str,
    *,
    session_id: str = SESSION,
    project_id: str | None = PROJECT,
) -> NewSaid:
    return NewSaid(
        session_id=session_id,
        entry_uuid=entry_uuid,
        project_id=project_id,
        directory="/work/repo",
        text=f"words of {entry_uuid}",
        text_cut=False,
        question="Merge it now?",
        question_cut=True,
    )


def _write(store: Store, new: NewSaid, expires_at: datetime = LATER) -> int:
    with store.write() as transaction:
        return record_said(transaction, new, now=NOW, expires_at=expires_at)


def _number_of_rows(store: Store) -> int:
    with store.read() as transaction:
        return int(
            transaction.execute("SELECT COUNT(*) FROM said_records").fetchone()[0]
        )


def test_a_record_reads_back_as_written(store: Store) -> None:
    number = _write(store, _new("u1"))

    with store.read() as transaction:
        record = get_said(transaction, number, NOW)

    assert record is not None
    assert (record.id, record.session_id, record.entry_uuid) == (number, SESSION, "u1")
    assert (record.machine, record.project_id) == (LOCAL_MACHINE_NAME, PROJECT)
    assert (record.directory, record.text) == ("/work/repo", "words of u1")
    assert (record.text_cut, record.question_cut) == (False, True)
    assert record.question == "Merge it now?"
    assert (record.written_at, record.expires_at) == (NOW, LATER)
    assert record.source is SaidSource.SESSION


def test_the_same_entry_twice_is_one_record_and_uses_no_number(store: Store) -> None:
    first = _write(store, _new("u1"))
    assert _write(store, _new("u1")) == first
    assert _number_of_rows(store) == 1

    assert _write(store, _new("u2")) == first + 1
    assert _write(store, _new("u1", session_id="session-2")) == first + 2


def test_an_expired_row_that_was_not_swept_is_in_no_read(store: Store) -> None:
    expired = _write(store, _new("u1"), expires_at=NOW)
    kept = _write(store, _new("u2"), expires_at=NOW + timedelta(seconds=1))

    with store.read() as transaction:
        assert get_said(transaction, expired, NOW) is None
        of_session = said_of_session(transaction, SESSION, NOW, 20)
        at_place = said_at_place(transaction, LOCAL_MACHINE_NAME, PROJECT, NOW, 20)

    assert [record.id for record in of_session] == [kept]
    assert [record.id for record in at_place] == [kept]
    assert _number_of_rows(store) == 2


def test_the_sweep_deletes_what_has_expired_and_no_more(store: Store) -> None:
    _write(store, _new("u1"), expires_at=NOW)
    kept = _write(store, _new("u2"), expires_at=NOW + timedelta(seconds=1))

    with store.write() as transaction:
        delete_expired_said(transaction, NOW)

    assert _number_of_rows(store) == 1
    with store.read() as transaction:
        assert get_said(transaction, kept, NOW) is not None


def test_a_deleted_number_is_never_given_again(store: Store) -> None:
    with store.read() as transaction:
        assert highest_said_number(transaction) == 0
    _write(store, _new("u1"))
    newest = _write(store, _new("u2"), expires_at=NOW)

    with store.write() as transaction:
        delete_expired_said(transaction, NOW)
        assert highest_said_number(transaction) == newest

    assert _write(store, _new("u3")) == newest + 1


def test_the_lists_are_newest_first_limited_and_of_one_place(store: Store) -> None:
    numbers = [_write(store, _new(f"u{index}")) for index in range(3)]
    other_project = _write(store, _new("o1", project_id="project-2"))
    no_project = _write(store, _new("o2", project_id=None))
    other_session = _write(store, _new("o3", session_id="session-2"))

    with store.read() as transaction:
        limited = said_of_session(transaction, SESSION, NOW, 2)
        at_place = said_at_place(transaction, LOCAL_MACHINE_NAME, PROJECT, NOW, 20)
        elsewhere = said_at_place(transaction, "laptop", PROJECT, NOW, 20)
        second = said_at_place(transaction, LOCAL_MACHINE_NAME, "project-2", NOW, 20)

    assert [record.id for record in limited] == [no_project, other_project]
    assert [record.id for record in at_place] == [other_session, *reversed(numbers)]
    assert elsewhere == []
    assert [record.id for record in second] == [other_project]


def _act_as_the_owner(store: Store) -> None:
    with store.read() as transaction:
        owner_id = the_owner(transaction)
    store.act_as_owner(owner_id)


def test_words_of_the_page_need_an_owner_and_no_machine(store: Store) -> None:
    before = _write(store, _new("u1"))
    _act_as_the_owner(store)

    with store.write() as transaction:
        number = record_page_words(
            transaction, " Friday\n", "now?", "key-1", now=NOW, expires_at=LATER
        )

    with store.read() as transaction:
        record = get_said(transaction, number, NOW)
    assert number == before + 1
    assert record is not None
    assert record.source is SaidSource.PAGE
    assert (record.session_id, record.machine, record.directory) == (None, None, None)
    assert (record.project_id, record.entry_uuid) == (None, "key-1")
    assert (record.text, record.question) == (" Friday\n", "now?")
    assert (record.text_cut, record.question_cut) == (False, False)
    assert (record.written_at, record.expires_at) == (NOW, LATER)


def test_words_of_a_session_still_need_a_machine(store: Store) -> None:
    _act_as_the_owner(store)

    with pytest.raises(NoActingMachineError):
        _write(store, _new("u1"))

    assert _number_of_rows(store) == 0
