"""``said_record``: what it keeps, repeats, expiry and refusals (slice 271, D3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from hub.call_support import machine_with_token
from store.message_support import NOW
from user_configs import user_config

from amoeba.config.user_config import UserConfig
from amoeba.operations.said_models import (
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
)
from amoeba.operations.steps.dispatch import StepDocumentError, StepEdges, run_step
from amoeba.operations.steps.models_said import SaidRecordReply
from amoeba.store.machines import (
    LOCAL_MACHINE_NAME,
    ActingMachine,
    machine_id_by_name,
)
from amoeba.store.said import SaidRecord, get_said, highest_said_number
from amoeba.store.store import Store
from amoeba.store.vocabulary import SaidSource
from operations.message_support import RECIPIENT, open_message_store

CONFIG = user_config()
KEEP = timedelta(days=CONFIG.said_keep_days)
SESSION = "session-1"
MARKER = "XQZMARKERXQZ"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


def _document(
    entry_uuid: str = "entry-1",
    *,
    here: dict[str, str] | None = None,
    **entry: Any,
) -> dict[str, Any]:
    return {
        "session_id": SESSION,
        "here": here if here is not None else {"project_id": RECIPIENT},
        "directory": "/work",
        "entry": {
            "entry_uuid": entry_uuid,
            "text": "merge it now",
            "text_cut": False,
            "question": "shall I merge?",
            "question_cut": False,
            **entry,
        },
    }


def _record(
    store: Store,
    document: dict[str, Any],
    now: datetime = NOW,
    config: UserConfig = CONFIG,
) -> int:
    reply = run_step(
        "said_record", store, document, StepEdges(lambda: now, lambda: config)
    )
    assert isinstance(reply, SaidRecordReply)
    return reply.number


def _kept(store: Store, number: int, now: datetime = NOW) -> SaidRecord | None:
    with store.read() as transaction:
        return get_said(transaction, number, now)


def test_a_record_holds_the_entry_the_steps_clock_and_the_machine(
    store: Store,
) -> None:
    number = _record(store, _document(text_cut=True, question_cut=True))

    assert _kept(store, number) == SaidRecord(
        id=number,
        session_id=SESSION,
        entry_uuid="entry-1",
        machine=LOCAL_MACHINE_NAME,
        project_id=RECIPIENT,
        directory="/work",
        text="merge it now",
        text_cut=True,
        question="shall I merge?",
        question_cut=True,
        written_at=NOW,
        expires_at=NOW + KEEP,
        source=SaidSource.SESSION,
    )


def test_the_machine_is_the_one_the_call_acts_as(store: Store) -> None:
    with store.write() as transaction:
        machine_with_token(transaction, "beta", "0" * 64, NOW)
        beta = machine_id_by_name(transaction, "beta")
        owner_id = transaction.acting("said_records").owner_id
    assert beta is not None
    store.act_as(ActingMachine(beta, owner_id))

    record = _kept(store, _record(store, _document()))

    assert record is not None
    assert record.machine == "beta"


def test_a_repeat_returns_the_number_and_writes_nothing(store: Store) -> None:
    number = _record(store, _document())
    first = _kept(store, number)

    again = _record(
        store, _document(text="something else"), now=NOW + timedelta(hours=1)
    )

    assert again == number
    assert _kept(store, number) == first
    with store.read() as transaction:
        assert highest_said_number(transaction) == number


def test_a_directory_in_no_project_has_no_project(store: Store) -> None:
    number = _record(store, _document(here={"not_a_project": "no project here"}))

    record = _kept(store, number)
    assert record is not None
    assert record.project_id is None


def test_a_changed_keep_time_leaves_earlier_records_expiry(store: Store) -> None:
    first = _record(store, _document())
    shorter = CONFIG.model_copy(update={"said_keep_days": 1})

    second = _record(store, _document("entry-2"), config=shorter)

    kept, newer = _kept(store, first), _kept(store, second)
    assert kept is not None and newer is not None
    assert kept.expires_at == NOW + KEEP
    assert newer.expires_at == NOW + timedelta(days=1)


def test_the_next_call_deletes_an_expired_row(store: Store) -> None:
    first = _record(store, _document())

    _record(store, _document("entry-2"), now=NOW + KEEP)

    # Asked at the first one's own time, so only a deleted row is absent.
    assert _kept(store, first) is None


def test_the_longest_text_and_question_are_accepted(store: Store) -> None:
    number = _record(
        store,
        _document(
            text="t" * SAID_TEXT_MAX_CHARS,
            question="q" * SAID_QUESTION_MAX_CHARS,
        ),
    )

    assert _kept(store, number) is not None


@pytest.mark.parametrize(
    ("field", "limit"),
    [("text", SAID_TEXT_MAX_CHARS), ("question", SAID_QUESTION_MAX_CHARS)],
)
def test_a_value_over_its_limit_is_refused_and_not_quoted(
    store: Store, field: str, limit: int
) -> None:
    over = (MARKER * (limit // len(MARKER) + 1))[: limit + 1]

    document = _document()
    document["entry"][field] = over

    with pytest.raises(StepDocumentError) as error:
        _record(store, document)

    assert field in str(error.value)
    assert MARKER not in str(error.value)
    with store.read() as transaction:
        assert highest_said_number(transaction) == 0
