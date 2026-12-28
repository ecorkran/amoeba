"""Cases for the activity tests: one in every state, as they are stored (slice 320,
D7)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Final

from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityEvent
from store.activity_expected import ExpectedLine, line
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    DESKTOP,
    HEIR,
    LOCAL,
    OLD,
    ONE,
    PROGRAMS_OF,
    READ_AT,
    TWO,
    at,
)
from store.case_support import case_row, insert_case_row

#: Past ``READ_AT``, for a time that has not come when the list is read.
LATER: Final = READ_AT + timedelta(days=5)
KEPT_UNTIL: Final = READ_AT + timedelta(days=100)
#: No session's report names it.
UNKNOWN_CONVERSATION: Final = "conversation-unknown"


def add_case(  # noqa: PLR0913 - whose, where, and what differs by state
    transaction: Transaction,
    state: CaseState,
    opened: datetime,
    *,
    member: str | None = TWO,
    machine: str = DESKTOP,
    conversation: str = UNKNOWN_CONVERSATION,
    changed_at: datetime | None = None,
    judge_by: datetime = LATER,
    closes_at: datetime = LATER,
    expires_at: datetime = KEPT_UNTIL,
    **changed: object,
) -> int:
    """A case with its times; the number it got."""
    return insert_case_row(
        transaction,
        case_row(
            state,
            member_id=member,
            machine=machine,
            conversation_id=conversation,
            opened_at=encode_timestamp(opened),
            state_changed_at=encode_timestamp(changed_at or opened),
            judge_by=encode_timestamp(judge_by),
            closes_at=encode_timestamp(closes_at),
            expires_at=encode_timestamp(expires_at),
            **changed,
        ),
    )


def seed_cases(store: Store) -> list[ExpectedLine]:
    """A case in every state, one the hook never came back to, one declined, and both
    ways a case closes; their lines, newest first. They open from minute 50 and close
    from minute 60."""
    state, reason = CaseState, CaseReason
    with store.write() as transaction:
        judging = add_case(
            transaction, state.JUDGING, at(50), member=ONE, machine=LOCAL
        )
        settled = add_case(
            transaction,
            state.SETTLED,
            at(51),
            conversation="conversation-1",
            judged_at=encode_timestamp(at(52)),
        )
        left = add_case(
            transaction,
            state.FOR_PM,
            at(52),
            member=BOTH,
            machine=LOCAL,
            decision="Only the PM can say.",
        )
        lapsed = add_case(
            transaction, state.JUDGING, at(53), member=None, judge_by=at(54)
        )
        declined = add_case(
            transaction,
            state.FOR_PM,
            at(54),
            decision="Take the first.",
            decision_no=2,
            judged_at=encode_timestamp(at(55)),
            reason=reason.DECLINED.value,
            detail="I will wait for the PM.",
        )
        answered = add_case(
            transaction,
            state.CLOSED,
            at(55),
            member=HEIR,
            machine=OLD,
            changed_at=at(60),
            closed_reason=CaseClosedReason.HE_WROTE.value,
            closed_said=1,
            closed_words="Take the second.",
        )
        aged = add_case(
            transaction,
            state.CLOSED,
            at(56),
            changed_at=at(61),
            closes_at=at(61),
            reason=reason.MODEL_FAILED.value,
            detail="the call ran out of time",
        )

    opened, closed = ActivityEvent.CASE_OPENED, ActivityEvent.CASE_CLOSED
    return [
        line(closed, aged, at(61), [TWO], [BETA], DESKTOP),
        line(closed, answered, at(60), [HEIR], [BETA], OLD),
        line(opened, aged, at(56), [TWO], [BETA], DESKTOP),
        line(opened, answered, at(55), [HEIR], [BETA], OLD),
        line(opened, declined, at(54), [TWO], [BETA], DESKTOP),
        line(opened, lapsed, at(53), [], [], DESKTOP),
        line(opened, left, at(52), [BOTH], PROGRAMS_OF[BOTH], LOCAL),
        line(opened, settled, at(51), [TWO], [BETA], DESKTOP),
        line(opened, judging, at(50), [ONE], [ALPHA], LOCAL),
    ]
