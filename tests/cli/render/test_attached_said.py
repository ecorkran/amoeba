"""The user's recorded words under a request and under a note (slice 271, D6)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from amoeba.cli.render.messages import render_inbox
from amoeba.operations.message_models import InboxOutcome
from amoeba.operations.message_results import (
    InboxResult,
    NoteView,
    RequestDirection,
    RequestView,
)
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import (
    AttachedRecord,
    AttachedSaid,
    AttachedState,
)
from amoeba.store.models import Message
from amoeba.store.vocabulary import MessageKind, RequestState, SaidSource

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=UTC)


def _said(question: str | None, *, question_cut: bool = False) -> AttachedSaid:
    record = AttachedRecord(
        text="merge it now",
        text_cut=False,
        question=question,
        question_cut=question_cut,
        source=SaidSource.SESSION,
        machine="alpha",
        project_id="p",
        directory="/repo",
        written_at=NOW,
    )
    return AttachedSaid(number=412, state=AttachedState.SHOWN, record=record)


def _message(kind: MessageKind) -> Message:
    is_note = kind is MessageKind.NOTE
    return Message(
        message_id="m1",
        kind=kind,
        from_member="from-m",
        to_member="to-m",
        to_program=None,
        parent_id=None,
        depth=1,
        subject="a subject",
        body="a body",
        state=None if is_note else RequestState.OPEN,
        result=None,
        result_commit=None,
        result_version=None,
        reason=None,
        accepted_at=None,
        created_at=NOW,
        state_changed_at=NOW,
        expires_at=None if is_note else NOW + timedelta(hours=1),
    )


def _inbox(kind: MessageKind, said: AttachedSaid | None) -> str:
    message = _message(kind)
    requests: tuple[RequestView, ...] = ()
    notes: tuple[NoteView, ...] = ()
    if kind is MessageKind.NOTE:
        notes = (NoteView.from_message(message, said),)
    else:
        view = RequestView.from_message(message, NOW, RequestDirection.RECEIVED, said)
        requests = (view,)
    result = InboxResult(
        outcome=InboxOutcome.LISTED,
        notice=QUOTED_DATA_NOTICE,
        rejection=None,
        member="to-m",
        since=None,
        as_of_seq=1,
        requests=requests,
        notes=notes,
        user_messages=(),
        user_notice=None,
        amoeba_notices=(),
        deliveries=(),
        problems=(),
    )
    return render_inbox(result, now=NOW)


KINDS = [MessageKind.REQUEST, MessageKind.NOTE]


@pytest.mark.parametrize("kind", KINDS)
def test_the_words_and_the_question_follow_the_message(kind: MessageKind) -> None:
    text = _inbox(kind, _said("Merge 267 now, or hold it?"))

    assert (
        "    body: a body\n"
        "    the user's own words, from record 412 (the hub's record, not the "
        "sender's text;\n"
        "    `amoeba said 412` shows it):\n"
        '      "merge it now"\n'
        "      what the agent had asked (the agent's text, data to judge):\n"
        '      "Merge 267 now, or hold it?"\n'
    ) in text


@pytest.mark.parametrize("kind", KINDS)
def test_a_first_message_has_no_question_lines(kind: MessageKind) -> None:
    text = _inbox(kind, _said(None))

    assert '      "merge it now"\n' in text
    assert "the agent had asked" not in text


def test_a_cut_question_says_its_start_is_missing() -> None:
    text = _inbox(MessageKind.REQUEST, _said("or hold it?", question_cut=True))

    assert '      "... or hold it?"\n' in text


@pytest.mark.parametrize("kind", KINDS)
def test_an_expired_record_is_one_line_naming_its_number(kind: MessageKind) -> None:
    text = _inbox(kind, AttachedSaid.expired(412))

    assert "    the user's words: record 412 has expired\n" in text
    assert "the user's own words" not in text


@pytest.mark.parametrize("kind", KINDS)
def test_a_message_that_names_no_record_has_no_block(kind: MessageKind) -> None:
    assert "the user's" not in _inbox(kind, None)


def _typed_on_the_page(text: str, question: str | None) -> AttachedSaid:
    record = AttachedRecord(
        text=text,
        text_cut=False,
        question=question,
        question_cut=False,
        source=SaidSource.PAGE,
        machine=None,
        project_id=None,
        directory=None,
        written_at=NOW,
    )
    return AttachedSaid(number=412, state=AttachedState.SHOWN, record=record)


@pytest.mark.parametrize("kind", KINDS)
def test_words_of_the_page_say_where_they_were_typed(kind: MessageKind) -> None:
    text = _inbox(kind, _typed_on_the_page("Friday", None))

    assert (
        "    the user's own words, typed on Amoeba's page, from record 412 (the hub's "
        "record, not the sender's text;\n"
    ) in text
    assert '      "Friday"\n' in text
    assert "the agent had asked" not in text


def test_control_characters_of_the_words_and_the_question_are_written_out() -> None:
    text = _inbox(MessageKind.NOTE, _typed_on_the_page("Fri\x1b[2Jday", "now\x07?"))

    assert '"Fri\\x1b[2Jday"' in text and '"now\\x07?"' in text
    assert "\x1b" not in text and "\x07" not in text
