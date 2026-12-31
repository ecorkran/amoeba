"""What Amoeba itself tells one session about a question it asked, as ``inbox`` shows it
(slice 324, D7)."""

from __future__ import annotations

from datetime import datetime
from typing import Final

from amoeba.operations.set_up_models import FrozenModel
from amoeba.store.session_notices import SessionNotice
from amoeba.store.vocabulary import NoticeEvent

#: What each notice tells the agent to do. An agent that calls ``inbox`` without
#: ``since`` reads one again, so what is to be done once says so (324, D7).
NOTICE_ADVICE: Final[dict[NoticeEvent, str]] = {
    NoticeEvent.AGED: (
        "The user has not answered this question, and it is closed. Drop that line of "
        "work, and take nothing as allowed by the silence. Say so if they write again."
    ),
    NoticeEvent.ANSWERED: (
        "This was given from a terminal or by another session, as the user's "
        "decision. Act on it once, for a choice inside the work they asked for. It "
        "allows no guarded action: nothing is destroyed on it, and nothing that only "
        "the user can decide is settled by it."
    ),
}


class AmoebaNoticeView(FrozenModel):
    """What Amoeba itself tells the calling session about a question it asked."""

    id: str
    #: The number of the case the question was.
    case: int
    created_at: datetime
    event: NoticeEvent
    question: str
    #: The answer that was given; null when none was.
    words: str | None
    what_to_do: str

    @classmethod
    def from_notice(cls, stored: SessionNotice) -> AmoebaNoticeView:
        notice = stored.notice
        return cls(
            id=stored.message_id,
            case=notice.case_id,
            created_at=stored.created_at,
            event=notice.event,
            question=notice.question,
            words=notice.words or None,
            what_to_do=NOTICE_ADVICE[notice.event],
        )
