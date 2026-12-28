"""The two sources of the stand-in's cases in the activity list (slice 320, D7).

Both belong to the case's member, on the machine whose session handed it over. A case
in no member's checkout is in the whole list and under its machine only.
"""

from __future__ import annotations

from typing import Final

from amoeba.store.sql_activity import Source
from amoeba.store.sql_activity_columns import columns, session_of, start_of
from amoeba.store.sql_activity_filters import UnreadClause, in_program, is_one_of
from amoeba.store.sql_cases import IS_CLOSED
from amoeba.store.vocabulary import ActivityEvent

#: What ``store.cases.status_at`` takes.
_FACTS: Final = (
    "r.state, r.reason, r.closed_reason, r.state_changed_at, r.judge_by, r.closes_at"
)


def _source(
    event: ActivityEvent,
    *,
    index: str,
    time: str,
    text: str,
    index_condition: str = "TRUE",
    unread_clause: UnreadClause | None = None,
) -> Source:
    return Source(
        event=event,
        table="cases",
        index=index,
        time=time,
        keys=("r.case_id",),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        machine_clause=is_one_of("r.machine"),
        columns=columns(
            member="r.member_id",
            machine="r.machine",
            session=session_of("r.conversation_id"),
            text=start_of(text),
            about=start_of("r.asked"),
        ),
        facts=_FACTS,
        index_condition=index_condition,
        unread_clause=unread_clause,
    )


#: The judge's text, or with none what failed.
CASE_OPENED: Final = _source(
    ActivityEvent.CASE_OPENED,
    index="cases_opened",
    time="r.opened_at",
    text="COALESCE(r.decision, r.detail)",
    unread_clause=UnreadClause.CASE,
)
#: At the time its wait ended; one that aged, at its ``closes_at``.
CASE_CLOSED: Final = _source(
    ActivityEvent.CASE_CLOSED,
    index="cases_closed",
    time="r.state_changed_at",
    text="r.closed_words",
    index_condition=f"r.{IS_CLOSED}",
)
