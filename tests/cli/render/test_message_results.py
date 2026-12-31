"""The text of ``send``, ``inbox``, ``reply`` and ``cancel`` results (slice 240)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from amoeba.cli.render.messages import (
    render_cancel,
    render_inbox,
    render_reply,
    render_send,
)
from amoeba.cli.render.user_message import user_message_lines
from amoeba.operations.message_models import (
    CancelOutcome,
    InboxOutcome,
    ReplyOutcome,
    SendOutcome,
)
from amoeba.operations.message_results import (
    CancelResult,
    InboxResult,
    ReplyResult,
    RequestDirection,
    RequestView,
    SendResult,
)
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.vocabulary import RequestState, UserMessageState
from cli.render.test_user_message import view as user_message

NOW = datetime(2026, 11, 14, 12, 0, tzinfo=UTC)


def test_a_rejection_prints_its_code_and_each_problem() -> None:
    result = SendResult.rejected(RejectCode.ID_REUSED, ("first", "second"))

    assert render_send(result, now=NOW) == (
        "rejected: id_reused: first\nrejected: id_reused: second\n"
    )


def test_a_rejected_result_without_a_code_is_a_bug_not_an_empty_code() -> None:
    with pytest.raises(ValueError, match="rejection code"):
        render_send(
            SendResult(
                outcome=SendOutcome.REJECTED,
                notice=QUOTED_DATA_NOTICE,
                rejection=None,
                request=None,
                note=None,
                problems=("p",),
            ),
            now=NOW,
        )
    with pytest.raises(ValueError, match="rejection code"):
        render_reply(
            ReplyResult(
                outcome=ReplyOutcome.REJECTED,
                notice=QUOTED_DATA_NOTICE,
                rejection=None,
                request=None,
                user_message=None,
                problems=("p",),
            ),
            now=NOW,
        )
    with pytest.raises(ValueError, match="rejection code"):
        render_cancel(
            CancelResult(
                outcome=CancelOutcome.REJECTED,
                notice=QUOTED_DATA_NOTICE,
                rejection=None,
                request=None,
                problems=("p",),
            ),
            now=NOW,
        )
    with pytest.raises(ValueError, match="rejection code"):
        render_inbox(
            InboxResult(
                outcome=InboxOutcome.REJECTED,
                notice=QUOTED_DATA_NOTICE,
                rejection=None,
                member=None,
                since=None,
                as_of_seq=None,
                requests=(),
                notes=(),
                user_messages=(),
                user_notice=None,
                amoeba_notices=(),
                deliveries=(),
                problems=("p",),
            ),
            now=NOW,
        )


def _reply_applied(message: UserMessageView) -> ReplyResult:
    return ReplyResult(
        outcome=ReplyOutcome.APPLIED,
        notice=QUOTED_DATA_NOTICE,
        rejection=None,
        request=None,
        user_message=message,
        problems=(),
    )


def test_an_applied_answer_prints_the_users_message_without_the_repos_notice() -> None:
    message = user_message(state=UserMessageState.ANSWERED, reply="Will do.")

    text = render_reply(_reply_applied(message), now=NOW)

    head, *block = text.splitlines()
    assert head == "answered: user:412"
    assert block == user_message_lines(message, 1)
    assert "Will do." in text
    assert QUOTED_DATA_NOTICE not in text


def test_a_reply_to_a_request_prints_the_request_after_the_notice() -> None:
    request = RequestView(
        id="ask-1",
        direction=RequestDirection.RECEIVED,
        from_member="p1",
        to_member="p2",
        parent_id=None,
        depth=1,
        subject="a subject",
        body="a body",
        state=RequestState.ACCEPTED,
        result=None,
        result_commit=None,
        result_version=None,
        reason=None,
        created_at=NOW,
        accepted_at=NOW,
        state_changed_at=NOW,
        expires_at=NOW,
        said=None,
    )
    result = ReplyResult(
        outcome=ReplyOutcome.APPLIED,
        notice=QUOTED_DATA_NOTICE,
        rejection=None,
        request=request,
        user_message=None,
        problems=(),
    )

    notice, head, *block = render_reply(result, now=NOW).splitlines()

    assert (notice, head) == (QUOTED_DATA_NOTICE, "accepted: ask-1")
    assert any("a subject" in line for line in block)


def test_a_rejected_answer_prints_its_code() -> None:
    result = ReplyResult.rejected(RejectCode.NOT_ADDRESSEE, ("another session's",))

    assert render_reply(result, now=NOW) == (
        "rejected: not_addressee: another session's\n"
    )
