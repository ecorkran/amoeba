"""The two sources of the user's messages in the activity list (slice 386, D7).

Both belong to the member the message was sent to, on its session's machine.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.sql_activity import Source
from amoeba.store.sql_activity_columns import columns, start_of
from amoeba.store.sql_activity_filters import in_program, is_one_of
from amoeba.store.sql_messages import ENDED_MESSAGE
from amoeba.store.sql_sessions import LIVE_SESSION
from amoeba.store.vocabulary import ActivityEvent, MessageKind

_USER_ROW: Final = f"r.kind = '{MessageKind.USER.value}'"
#: What ``store.user_messages.state_of`` takes, and the reason. An open message's state
#: depends on whether its session is live for its member (D4).
_FACTS: Final = (
    f"r.state, {start_of('r.reason')}, r.expires_at, "
    "EXISTS (SELECT 1 FROM sessions WHERE sessions.session_id = r.to_session "
    f"AND sessions.member_id = r.to_member AND {LIVE_SESSION})"
)


def _source(  # noqa: PLR0913 - what differs between the two
    event: ActivityEvent,
    *,
    index: str,
    time: str,
    text: str,
    about: str,
    index_condition: str = "TRUE",
) -> Source:
    return Source(
        event=event,
        table="messages",
        index=index,
        time=time,
        keys=("r.message_id",),
        member_clause=is_one_of("r.to_member"),
        program_clause=in_program("r.to_member"),
        machine_clause=is_one_of("r.to_machine"),
        columns=columns(
            member="r.to_member",
            machine="r.to_machine",
            session="r.to_session",
            text=start_of(text),
            about=start_of(about),
        ),
        facts=_FACTS,
        facts_take_heartbeat=True,
        index_condition=index_condition,
        condition=_USER_ROW,
    )


MESSAGE_SENT: Final = _source(
    ActivityEvent.MESSAGE_SENT,
    index="messages_sent",
    time="r.created_at",
    text="r.body",
    about="r.question",
)
#: Of every state but ``open``. A dropped message's line is at the time it was dropped.
MESSAGE_ENDED: Final = _source(
    ActivityEvent.MESSAGE_ENDED,
    index="messages_ended",
    time="r.state_changed_at",
    text="r.result",
    about="r.body",
    index_condition=f"r.{ENDED_MESSAGE}",
)
