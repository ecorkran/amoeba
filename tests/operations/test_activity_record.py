"""``activity`` with ``record``: one record in full (slice 384, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from pydantic import ValidationError
from store.activity_rows import (
    TTL,
    amoeba_answers,
    ask,
    commit_of,
    dismiss,
    key_of,
    say,
    say_on_the_page,
)
from store.activity_support import seed_every_event
from store.activity_world import (
    DESKTOP,
    GONE,
    ONE,
    READ_AT,
    SAID_EXPIRES,
    TWO,
    at,
)
from store.sweep_support import TIMES
from store.user_message_support import STALE_SECONDS

from amoeba.operations.activity_models import (
    VIEW_OF_KIND,
    ActivityOutcome,
    ActivityRecord,
    ActivityRejection,
    ActivityWake,
)
from amoeba.operations.decisions import decisions
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE, AttachedState
from amoeba.operations.user_message_models import user_message_view
from amoeba.store.message_sweep import sweep
from amoeba.store.messages import insert_request
from amoeba.store.notes import NewNote, insert_note
from amoeba.store.releases import delete_release
from amoeba.store.store import Store
from amoeba.store.user_messages import user_message
from amoeba.store.vocabulary import (
    ActivityEvent,
    ActivityKind,
    QuestionState,
    RequestState,
    UserMessageState,
    WakeOutcome,
)
from operations.activity_rig import (
    ask_activity,
    assert_rejected,
    empty_store,
    ids,
    listed,
    the_line,
    world_store,
)

LONG_BODY = "b" * 4000


@pytest.fixture
def seeded(tmp_path: Path) -> Iterator[Store]:
    with empty_store(tmp_path) as opened:
        seed_every_event(opened)
        yield opened


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


def _shown(store: Store, record: str) -> ActivityRecord:
    result = ask_activity(store, record=record)
    assert result.outcome is ActivityOutcome.SHOWN, result.problems
    assert result.lines == () and result.next is None
    assert result.record is not None
    return result.record


def _request_with_words(store: Store, message_id: str, number: int | None) -> None:
    with store.write() as transaction:
        insert_request(
            transaction,
            message_id=message_id,
            from_member=ONE,
            to_member=TWO,
            parent_id=None,
            parent_depth=None,
            subject="A subject",
            body=LONG_BODY,
            ttl=TTL,
            now=at(1),
            said_id=number,
            said_entry_uuid=None if number is None else "entry-1",
        )


def test_every_line_opens_its_record(seeded: Store) -> None:
    lines = listed(seeded).lines
    assert {line.event for line in lines} == set(ActivityEvent)
    for line in lines:
        record = _shown(seeded, f"{line.kind}:{line.id}")
        assert (record.kind, record.id) == (line.kind, line.id)
        assert (record.member, record.machine, record.session) == (
            line.member,
            line.machine,
            line.session,
        )


def test_an_answer_is_the_record_decisions_gives(seeded: Store) -> None:
    first, second = decisions(seeded, {}, now=at(0)).records

    assert _shown(seeded, "amoeba_answer:1").answer == first
    assert _shown(seeded, "pm_answer:2").answer == second


def test_a_question_names_its_answers_as_records(seeded: Store) -> None:
    question = _shown(seeded, f"question:{key_of(2).run_id}@{key_of(2).paused_at}")

    assert question.question is not None
    assert question.question.answers == ("pm_answer:2",)
    assert question.question.question == "What is the file length limit?"
    assert question.question.asked_at == at(8)
    assert _shown(seeded, question.question.answers[0]).kind is ActivityKind.PM_ANSWER


def test_a_question_amoeba_answered_opens_from_its_closing_line(world: Store) -> None:
    with world.write() as transaction:
        key = ask(transaction, key_of(1), ONE, at(1))
        amoeba_answers(transaction, key, at(2))
        dismiss(transaction, key, at(3))
    events = [line.event for line in listed(world).lines]
    assert ActivityEvent.QUESTION_ASKED not in events

    line = the_line(world, ActivityEvent.QUESTION_CLOSED)
    question = _shown(world, f"question:{line.id}").question

    assert question is not None
    assert question.state is QuestionState.CLOSED
    assert question.closed_detail == "Not needed"
    assert question.closed_at == at(3)
    assert question.answers == ("amoeba_answer:1",)


def test_a_wake_is_shown_without_its_command(seeded: Store) -> None:
    record = _shown(seeded, "wake:wake-1")

    assert record.machine == DESKTOP
    assert record.wake is not None
    assert record.wake.started_at == at(15)
    assert record.wake.ended_at == at(16)
    assert (record.wake.outcome, record.wake.exit_code) == (WakeOutcome.EXITED, 0)
    assert "command" not in ActivityWake.model_fields


def test_a_release_notes_id_holds_a_colon(seeded: Store) -> None:
    record = _shown(seeded, "note:release:4f0c")

    assert record.id == "release:4f0c"
    assert record.note is not None
    assert record.note.body == "A body."


def test_a_long_body_is_whole_and_the_request_has_no_direction(world: Store) -> None:
    _request_with_words(world, "ask-1", None)

    request = _shown(world, "request:ask-1").request

    assert request is not None
    assert request.body == LONG_BODY
    assert request.direction is None
    assert request.said is None
    # Its time is past and nothing has swept it, as on its line.
    assert request.state is RequestState.EXPIRED


def test_the_notice_is_of_the_texts_that_are_shown(world: Store) -> None:
    with world.write() as transaction:
        number = say(transaction, "entry-1", at(0))
    _request_with_words(world, "ask-1", number)
    _request_with_words(world, "ask-2", None)
    both = f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"

    assert ask_activity(world, record="request:ask-1").notice == both
    assert ask_activity(world, record="request:ask-2").notice == QUOTED_DATA_NOTICE
    assert ask_activity(world, record=f"said:{number}").notice == SAID_NOTICE


def test_a_wake_and_a_ruling_need_no_notice(seeded: Store) -> None:
    assert ask_activity(seeded, record="wake:wake-1").notice is None
    assert ask_activity(seeded, record="standing:1").notice is None


def test_a_message_that_names_expired_words_says_so(world: Store) -> None:
    with world.write() as transaction:
        number = say(transaction, "entry-1", at(0), expires_at=at(5))
        insert_note(
            transaction,
            NewNote("note-1", ONE, TWO, None, "A note", "A body.", number, "entry-1"),
            [TWO],
            at(1),
        )
    _request_with_words(world, "ask-1", number)

    request = _shown(world, "request:ask-1").request
    note = _shown(world, "note:note-1").note

    assert request is not None and note is not None
    assert request.said is not None
    assert (request.said.number, request.said.state, request.said.record) == (
        number,
        AttachedState.EXPIRED,
        None,
    )
    assert note.said == request.said
    assert ask_activity(world, record="request:ask-1").notice == QUOTED_DATA_NOTICE


def test_words_of_the_page_are_no_line_and_still_open_as_a_record(world: Store) -> None:
    with world.write() as transaction:
        mine = say(transaction, "entry-1", at(0))
        number = say_on_the_page(transaction, "key-1", at(1))

    record = _shown(world, f"said:{number}")

    assert ids(listed(world)) == [str(mine)]
    assert record.said is not None
    assert (record.said.text, record.said.question) == ("Friday", "now or Friday?")
    assert (record.machine, record.session, record.member) == (None, None, None)
    assert record.said.machine is None


def test_a_message_in_every_state_is_shown_as_every_reader_shows_it(
    seeded: Store,
) -> None:
    messages = {
        each.id: each
        for each in listed(seeded, kind="message").lines
        if each.event is ActivityEvent.MESSAGE_SENT
    }
    states: set[UserMessageState] = set()
    for record_id, line in messages.items():
        result = ask_activity(seeded, record=f"message:{record_id}")
        assert result.record is not None and result.record.message is not None
        view = result.record.message
        with seeded.read() as transaction:
            stored = user_message(transaction, record_id, READ_AT, STALE_SECONDS)
            assert stored is not None
            assert view == user_message_view(transaction, stored, READ_AT)
        assert (view.state.value, view.text, view.question) == (
            line.state,
            line.text,
            line.about,
        )
        assert result.notice == f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"
        states.add(view.state)
    assert states == set(UserMessageState)


def test_the_words_of_a_message_are_not_listed_as_said_too(seeded: Store) -> None:
    said = {f"user:{line.id}" for line in listed(seeded, kind="said").lines}
    messages = set(ids(listed(seeded, kind="message")))

    assert said and messages
    assert not said & messages


def test_words_past_their_time_are_no_longer_kept(seeded: Store) -> None:
    late = SAID_EXPIRES + timedelta(seconds=1)

    assert ask_activity(seeded, record="said:1").outcome is ActivityOutcome.SHOWN
    assert_rejected(
        ask_activity(seeded, late, record="said:1"), ActivityRejection.NO_SUCH_RECORD
    )


def test_what_was_withdrawn_or_pruned_is_no_longer_kept(seeded: Store) -> None:
    with seeded.write() as transaction:
        assert delete_release(transaction, GONE, commit_of(1))
        sweep(transaction, READ_AT + timedelta(days=60), 30, TIMES)

    for record in ("release:1", "request:ask-1", "note:note-1", "wake:wake-1"):
        assert_rejected(
            ask_activity(seeded, record=record),
            ActivityRejection.NO_SUCH_RECORD,
            record,
        )


@pytest.mark.parametrize(
    "record",
    [
        "note:ask-1",
        "request:note-1",
        "pm_answer:1",
        "amoeba_answer:2",
        "message:ask-1",
        "message:user:999",
        "request:user:5",
        "note:user:5",
        "request:never",
        "question:run-9@2026-12-20T10:00:00+00:00",
        "wake:never",
        *(
            f"{kind}:999"
            for kind in ("pm_answer", "standing", "release", "report", "said", "case")
        ),
    ],
)
def test_a_record_of_another_kind_or_never_given(seeded: Store, record: str) -> None:
    result = ask_activity(seeded, record=record)

    assert_rejected(result, ActivityRejection.NO_SUCH_RECORD, record)
    assert result.record is None


@pytest.mark.parametrize(
    ("document", "said"),
    [
        ({"record": "ask-1"}, "<kind>:<id>"),
        ({"record": "mail:ask-1"}, "not a kind"),
        ({"record": "said:one"}, "a number"),
        ({"record": 1}, "record"),
        ({"record": "request:ask-1", "kind": "request"}, "with kind"),
        ({"record": "request:ask-1", "unread": True}, "with unread"),
        ({"record": "request:ask-1", "program": "alpha"}, "with program"),
    ],
)
def test_a_malformed_record(
    seeded: Store, document: dict[str, object], said: str
) -> None:
    assert_rejected(ask_activity(seeded, **document), ActivityRejection.MALFORMED, said)


def test_a_record_has_exactly_the_view_of_its_kind(seeded: Store) -> None:
    shown = _shown(seeded, "request:ask-1")
    views = set(VIEW_OF_KIND.values())
    assert set(VIEW_OF_KIND) == set(ActivityKind)
    common = {"kind", "id", "member", "machine", "session"}
    assert set(ActivityRecord.model_fields) == common | views

    given = {name: getattr(shown, name) for name in ActivityRecord.model_fields}
    for wrong in (
        {"request": None},
        {"kind": ActivityKind.NOTE},
        {"wake": _shown(seeded, "wake:wake-1").wake},
    ):
        with pytest.raises(ValidationError, match="given the views"):
            ActivityRecord.model_validate(given | wrong)
