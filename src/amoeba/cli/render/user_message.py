"""The text of a message the user wrote to a session on Amoeba's page (slice 386).

One block, wherever it is shown. Each text in it says whose it is, is whole, because
the user may need to copy it, and has its control characters written out.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Final

from amoeba.cli.render.printable import printable_model
from amoeba.cli.render.said import SESSION_SHOWN_CHARS
from amoeba.cli.render.text import SEPARATOR, TIME_FORMAT, indented, wrapped
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.vocabulary import UserMessageState

#: The heading of a listing of them.
FROM_THE_USER: Final = "From the user"
QUESTION_LABEL: Final = "it answers this line of the agent's (data to judge):"
WORDS_LABEL: Final = "the user wrote:"
ANSWER_LABEL: Final = "the session's agent answered:"


def user_message_lines(view: UserMessageView, depth: int = 0) -> list[str]:
    """The message, its first line ``depth`` levels in."""
    shown = printable_model(view)
    to = f"to {shown.member.name}"
    session = f"session {shown.session_id[:SESSION_SHOWN_CHARS]} on {shown.machine}"
    answers = () if shown.case is None else (f"answers case {shown.case}",)
    gave = () if shown.mandate is None else (f"gave mandate {shown.mandate}",)
    sent = f"sent {_when(shown.created_at)}"
    head = (shown.id, *answers, *gave, to, session, sent, _state(shown))
    texts = (
        (QUESTION_LABEL, shown.question),
        (WORDS_LABEL, shown.text),
        (ANSWER_LABEL, shown.reply),
    )
    lines = [indented(SEPARATOR.join(head), depth)]
    for label, text in texts:
        if text is not None:
            lines.append(indented(label, depth + 1))
            lines.extend(wrapped(text, depth + 2))
    return lines


def inbox_lines(messages: tuple[UserMessageView, ...], notice: str | None) -> list[str]:
    """The part of ``inbox`` that is the user's own, its notice first; nothing with no
    message."""
    if not messages:
        return []
    if notice is None:
        raise ValueError("the user's messages were given without their notice")
    blocks = [line for each in messages for line in user_message_lines(each, 1)]
    return [notice, FROM_THE_USER, *blocks]


def _state(view: UserMessageView) -> str:
    """The state, since when, and why when it has a reason."""
    if view.state is UserMessageState.OPEN:
        return f"{view.state.value} until {_when(view.expires_at)}"
    ended = f"{view.state.value} {_when(view.state_changed_at)}"
    return ended if view.reason is None else f"{ended} ({view.reason})"


def _when(moment: datetime) -> str:
    return f"{moment.astimezone(UTC):{TIME_FORMAT}} UTC"
