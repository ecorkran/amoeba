"""An activity record's id, and the position a page resumes from (384 D1, D2)."""

from __future__ import annotations

import pytest

from amoeba.store.activity_position import (
    MAX_ROW_NUMBER,
    ActivityKey,
    ActivityPosition,
    key_from_text,
    key_text,
    position_from_text,
)
from amoeba.store.vocabulary import KIND_OF_EVENT, ActivityEvent, ActivityKind

AT = "2026-12-20T10:00:00+00:00"
PAUSED_AT = "2026-12-20T09:59:58.123456+00:00"
NUMBER_KINDS = (
    ActivityKind.AMOEBA_ANSWER,
    ActivityKind.PM_ANSWER,
    ActivityKind.STANDING,
    ActivityKind.RELEASE,
    ActivityKind.REPORT,
    ActivityKind.SAID,
    ActivityKind.CASE,
)
KEYS: dict[ActivityKind, tuple[ActivityKey, str]] = {
    ActivityKind.REQUEST: ("ask-1", "ask-1"),
    ActivityKind.NOTE: ("release:4f0c", "release:4f0c"),
    ActivityKind.WAKE: ("wake-1", "wake-1"),
    ActivityKind.MESSAGE: ("user:412", "user:412"),
    ActivityKind.QUESTION: (("run-1", PAUSED_AT), f"run-1@{PAUSED_AT}"),
    **{kind: (12, "12") for kind in NUMBER_KINDS},
}


@pytest.mark.parametrize("kind", ActivityKind)
def test_a_key_goes_to_text_and_back(kind: ActivityKind) -> None:
    key, text = KEYS[kind]

    assert key_text(kind, key) == text
    assert key_from_text(kind, text) == key


def test_a_question_is_split_at_the_last_mark() -> None:
    key = ("run@home", PAUSED_AT)

    text = key_text(ActivityKind.QUESTION, key)

    assert key_from_text(ActivityKind.QUESTION, text) == key


@pytest.mark.parametrize("kind", NUMBER_KINDS)
@pytest.mark.parametrize(
    "text", ["0", "-1", "1.0", str(MAX_ROW_NUMBER + 1), "x", "", "²", "9" * 5000]
)
def test_a_number_kind_refuses_what_is_no_row_number(
    kind: ActivityKind, text: str
) -> None:
    with pytest.raises(ValueError):
        key_from_text(kind, text)


def test_the_highest_number_is_a_key() -> None:
    text = str(MAX_ROW_NUMBER)

    assert key_from_text(ActivityKind.SAID, text) == MAX_ROW_NUMBER


@pytest.mark.parametrize("text", ["", "run-1", "@", "run-1@", f"@{PAUSED_AT}"])
def test_a_question_needs_both_parts(text: str) -> None:
    with pytest.raises(ValueError):
        key_from_text(ActivityKind.QUESTION, text)


@pytest.mark.parametrize(
    ("kind", "key"),
    [
        (ActivityKind.REQUEST, 1),
        (ActivityKind.SAID, "1"),
        (ActivityKind.QUESTION, "run-1"),
        (ActivityKind.WAKE, ("run-1", PAUSED_AT)),
    ],
)
def test_a_key_of_another_form_has_no_text(
    kind: ActivityKind, key: ActivityKey
) -> None:
    with pytest.raises(ValueError):
        key_text(kind, key)


@pytest.mark.parametrize("event", ActivityEvent)
def test_a_position_goes_to_text_and_back(event: ActivityEvent) -> None:
    position = ActivityPosition(AT, event, KEYS[KIND_OF_EVENT[event]][0])

    assert position_from_text(position.to_text()) == position


def test_an_id_may_hold_the_mark_between_parts() -> None:
    position = ActivityPosition(AT, ActivityEvent.NOTE_SENT, "a,b,c")

    assert position_from_text(position.to_text()) == position


@pytest.mark.parametrize(
    "text",
    ["", AT, f"{AT},note_sent", f"{AT},note_sent,", f"{AT},dance,1", f"{AT},wake,x"],
)
def test_what_is_no_position_is_refused(text: str) -> None:
    with pytest.raises(ValueError):
        position_from_text(text)


def _in_order(*positions: ActivityPosition) -> bool:
    keys = [position.sort_key for position in positions]
    return sorted(reversed(keys), reverse=True) == keys


def test_lines_of_one_time_go_by_event() -> None:
    assert _in_order(
        ActivityPosition(AT, ActivityEvent.REQUEST_SENT, "a"),
        ActivityPosition(AT, ActivityEvent.AMOEBA_ANSWERED, 1),
        ActivityPosition(AT, ActivityEvent.USER_SAID, 9),
    )


def test_numbers_compare_as_numbers() -> None:
    assert _in_order(
        ActivityPosition(AT, ActivityEvent.USER_SAID, 10),
        ActivityPosition(AT, ActivityEvent.USER_SAID, 9),
    )


def test_microseconds_are_later_than_their_second() -> None:
    assert _in_order(
        ActivityPosition("2026-12-20T10:00:00.5+00:00", ActivityEvent.USER_SAID, 1),
        ActivityPosition(AT, ActivityEvent.REQUEST_SENT, "z"),
    )


def test_questions_compare_as_the_pair() -> None:
    """``-`` sorts before ``@``, so the joined texts would give the other order."""
    assert _in_order(
        ActivityPosition(AT, ActivityEvent.QUESTION_ASKED, ("run-1", "a")),
        ActivityPosition(AT, ActivityEvent.QUESTION_ASKED, ("run", "a")),
    )


def test_every_event_has_a_kind_and_every_kind_an_event() -> None:
    assert set(KIND_OF_EVENT) == set(ActivityEvent)
    assert set(KIND_OF_EVENT.values()) == set(ActivityKind)
