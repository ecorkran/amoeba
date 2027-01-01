"""The text of a message the user wrote to a session (slice 386)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from amoeba.cli.render.messages import render_inbox
from amoeba.cli.render.user_message import (
    ANSWER_LABEL,
    QUESTION_LABEL,
    WORDS_LABEL,
    user_message_lines,
)
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.message_models import InboxOutcome
from amoeba.operations.message_results import InboxResult
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.user_message_models import USER_NOTICE, UserMessageView
from amoeba.store.vocabulary import UserMessageState

NOW = datetime(2026, 12, 27, 9, 30, tzinfo=UTC)
LATER = NOW + timedelta(minutes=4)


def view(**fields: Any) -> UserMessageView:
    values: dict[str, Any] = {
        "id": "user:412",
        "said": 412,
        "member": MemberName(id="p1", name="amoeba"),
        "session_id": "ab" * 16,
        "machine": "laptop",
        "text": "Friday.",
        "question": None,
        "state": UserMessageState.OPEN,
        "reason": None,
        "created_at": NOW,
        "state_changed_at": NOW,
        "expires_at": NOW + timedelta(hours=3),
        "reply": None,
        "case": None,
        "mandate": None,
        **fields,
    }
    return UserMessageView(**values)


def test_an_open_message_says_whom_it_is_to_and_until_when() -> None:
    assert user_message_lines(view()) == [
        "user:412 · to amoeba · session abababab on laptop · "
        "sent 2026-12-27 09:30 UTC · open until 2026-12-27 12:30 UTC",
        f"  {WORDS_LABEL}",
        "    Friday.",
    ]


def test_an_answer_to_a_case_says_which() -> None:
    head, *_ = user_message_lines(view(case=12))

    assert head.startswith("user:412 · answers case 12 · to amoeba · ")


def test_a_message_that_gave_a_mandate_says_which() -> None:
    head, *_ = user_message_lines(view(mandate=3))

    assert head.startswith("user:412 · gave mandate 3 · to amoeba · ")


@pytest.mark.parametrize("state", UserMessageState.ended())
def test_an_ended_message_says_how_and_when(state: UserMessageState) -> None:
    head, *_ = user_message_lines(view(state=state, state_changed_at=LATER))

    assert head.endswith(f"· {state.value} 2026-12-27 09:34 UTC")


def test_a_cancelled_message_says_why() -> None:
    cancelled = view(
        state=UserMessageState.CANCELLED,
        state_changed_at=LATER,
        reason="sent again as user:413",
    )

    assert user_message_lines(cancelled)[0].endswith("UTC (sent again as user:413)")


def test_each_text_says_whose_it_is_and_is_whole() -> None:
    words = "word " * 60
    lines = user_message_lines(
        view(
            state=UserMessageState.ANSWERED,
            question="now or Friday?",
            text=f"first\n\n{words}",
            reply="Will do.",
        ),
        depth=1,
    )

    question, wrote, answered = (
        lines.index(f"    {label}")
        for label in (QUESTION_LABEL, WORDS_LABEL, ANSWER_LABEL)
    )
    assert lines[question + 1 : wrote] == ["      now or Friday?"]
    assert " ".join(lines[wrote + 1 : answered]).split() == ["first", *words.split()]
    assert lines[answered + 1 :] == ["      Will do."]


def test_control_characters_are_written_out() -> None:
    lines = user_message_lines(
        view(text="Fri\x1b[2Jday", question="now\x07?", reply="ok\x1b]0;x\x07")
    )

    text = "\n".join(lines)
    assert "\x1b" not in text and "\x07" not in text
    assert "Fri\\x1b[2Jday" in text and "now\\x07?" in text and "ok\\x1b]0" in text


def _inbox(messages: tuple[UserMessageView, ...], notice: str | None) -> str:
    result = InboxResult(
        outcome=InboxOutcome.LISTED,
        notice=QUOTED_DATA_NOTICE,
        rejection=None,
        member="p1",
        since=None,
        as_of_seq=7,
        requests=(),
        notes=(),
        user_messages=messages,
        user_notice=notice,
        amoeba_notices=(),
        deliveries=(),
        problems=(),
    )
    return render_inbox(result, now=NOW)


def test_the_inbox_shows_the_users_messages_under_their_own_notice() -> None:
    text = _inbox((view(),), USER_NOTICE)

    assert text.startswith(f"{USER_NOTICE}\nFrom the user\n  user:412 · ")
    # No other repo's text follows, so the notice about it is not printed.
    assert QUOTED_DATA_NOTICE not in text
    assert text.endswith("as_of_seq: 7 (pass it as --since next time)\n")


def test_an_inbox_with_none_says_nothing_of_the_user() -> None:
    assert _inbox((), None).startswith("No requests.\n")


def test_messages_without_their_notice_are_a_bug() -> None:
    with pytest.raises(ValueError, match="without their notice"):
        _inbox((view(),), None)
