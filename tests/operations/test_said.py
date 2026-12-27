"""``said`` (slice 271, D4, D5): every outcome and every lookup rule."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.said import needs_here, said
from amoeba.operations.said_models import (
    SAID_LIST_LIMIT,
    SAID_NOTICE,
    SaidOutcome,
    SaidRejection,
    SaidResult,
)
from amoeba.store.said import NewSaid, record_page_words, record_said
from amoeba.store.store import Store
from amoeba.store.vocabulary import SaidSource

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=UTC)
PROJECT = "amoeba-project"
HERE = HereCaller(project_id=PROJECT)
KEPT = timedelta(days=30)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _write(
    store: Store,
    entry: str,
    *,
    session: str = "s1",
    project: str | None = PROJECT,
    expires_at: datetime = NOW + timedelta(days=30),
) -> int:
    new = NewSaid(
        session_id=session,
        entry_uuid=entry,
        project_id=project,
        directory="/repo",
        text=f"words of {entry}",
        text_cut=False,
        question=None,
        question_cut=False,
    )
    with store.write() as transaction:
        return record_said(transaction, new, now=NOW, expires_at=expires_at)


def _said(
    store: Store, document: object, here: HereCaller | HereNotAProject | None = None
) -> SaidResult:
    return said(store, document, here, lambda: NOW)


def _rows(store: Store) -> int:
    with store.read() as transaction:
        return transaction.execute("SELECT COUNT(*) FROM said_records").fetchone()[0]


def test_a_number_shows_its_record_with_the_notice(store: Store) -> None:
    number = _write(store, "e1")

    result = _said(store, {"number": number})

    assert result.outcome is SaidOutcome.SHOWN
    assert result.notice == SAID_NOTICE
    assert result.record is not None
    assert (result.record.id, result.record.text) == (number, "words of e1")
    assert result.record.machine == "local"


def test_words_of_the_page_are_found_by_number_and_in_no_list(store: Store) -> None:
    mine = _write(store, "e1")
    with store.write() as transaction:
        number = record_page_words(
            transaction, "Friday", "now?", "k1", now=NOW, expires_at=NOW + KEPT
        )

    nowhere = HereNotAProject(not_a_project="/tmp is no project")
    for here in (HERE, HereCaller(project_id="another-project"), nowhere, None):
        shown = _said(store, {"number": number}, here).record
        assert shown is not None
        assert (shown.text, shown.question) == ("Friday", "now?")
        assert (shown.source, shown.machine) == (SaidSource.PAGE, None)
    for listed in (_said(store, {}, HERE), _said(store, {"session": "s1"})):
        assert [record.id for record in listed.records] == [mine]


def test_a_session_lists_its_records_newest_first(store: Store) -> None:
    first = _write(store, "e1")
    _write(store, "other", session="s2")
    second = _write(store, "e2")

    result = _said(store, {"session": "s1"})

    assert result.outcome is SaidOutcome.LISTED
    assert [record.id for record in result.records] == [second, first]
    assert result.notice == SAID_NOTICE


def test_the_bare_form_lists_the_callers_project(store: Store) -> None:
    mine = _write(store, "e1")
    _write(store, "e2", project="another-project")
    _write(store, "e3", project=None)

    result = _said(store, {}, HERE)

    assert [record.id for record in result.records] == [mine]


def test_an_empty_list_carries_no_notice(store: Store) -> None:
    result = _said(store, {"session": "nobody"})

    assert (result.outcome, result.records, result.notice) == (
        SaidOutcome.LISTED,
        (),
        None,
    )


def test_a_directory_in_no_project_is_refused_with_the_way_on(store: Store) -> None:
    result = _said(store, {}, HereNotAProject(not_a_project="/tmp is no project"))

    assert result.outcome is SaidOutcome.REJECTED
    assert result.rejection is SaidRejection.NOT_A_PROJECT
    assert "--session" in result.problems[0]
    assert "number" in result.problems[0]


def test_a_list_holds_the_newest_twenty(store: Store) -> None:
    numbers = [_write(store, f"e{index}") for index in range(SAID_LIST_LIMIT + 3)]

    for result in (_said(store, {"session": "s1"}), _said(store, {}, HERE)):
        assert [record.id for record in result.records] == numbers[::-1][:20]


def test_a_swept_number_is_expired_and_one_never_given_is_unknown(
    store: Store,
) -> None:
    gone = _write(store, "e1", expires_at=NOW - timedelta(seconds=1))
    _said(store, {"session": "s1"})  # sweeps it

    expired = _said(store, {"number": gone})
    unknown = _said(store, {"number": gone + 1})

    assert (expired.outcome, expired.number) == (SaidOutcome.EXPIRED, gone)
    assert expired.record is None and expired.notice is None
    assert unknown.outcome is SaidOutcome.REJECTED
    assert unknown.rejection is SaidRejection.NO_SUCH_RECORD


def test_an_unswept_row_at_its_time_is_expired(store: Store) -> None:
    number = _write(store, "e1", expires_at=NOW)

    assert _said(store, {"number": number}).outcome is SaidOutcome.EXPIRED


def test_an_expired_row_is_left_out_of_lists(store: Store) -> None:
    _write(store, "old", expires_at=NOW)
    kept = _write(store, "new")

    for result in (_said(store, {"session": "s1"}), _said(store, {}, HERE)):
        assert [record.id for record in result.records] == [kept]


@pytest.mark.parametrize("by_number", [True, False])
def test_a_read_deletes_another_sessions_expired_row(
    store: Store, by_number: bool
) -> None:
    _write(store, "old", session="s2", expires_at=NOW)
    kept = _write(store, "new")

    _said(store, {"number": kept} if by_number else {"session": "s1"})

    assert _rows(store) == 1


@pytest.mark.parametrize(
    "document",
    [
        {"number": 1, "session": "s1"},
        {"session": "not a session"},
        {"session": ""},
        {"session": "a" * 65},
        {"number": 0},
        {"number": "1"},
        {"number": 2**63},
        {"other": 1},
        [],
    ],
)
def test_a_bad_request_is_malformed(store: Store, document: object) -> None:
    result = _said(store, document)

    assert result.outcome is SaidOutcome.REJECTED
    assert result.rejection is SaidRejection.MALFORMED
    assert result.problems
    assert not needs_here(document)


@pytest.mark.parametrize(
    ("document", "needed"),
    [({}, True), ({"number": 1}, False), ({"session": "s1"}, False)],
)
def test_only_the_bare_form_needs_the_caller(document: object, needed: bool) -> None:
    assert needs_here(document) is needed
