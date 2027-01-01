"""The questions that agents left at the end of a turn, and the sessions that wait, as
entries of ``needs_you`` (slice 324, D1, D2).

A case stands for its session: the session is an entry only while no case says what it
waits for. Which session a case belongs to is ``store.case_sessions``' one rule.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Final

from amoeba.operations.case_recommendation import recommendation_of, taken_words
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.needs_you_mandates import mandate_shown, start_again_commands
from amoeba.operations.needs_you_models import (
    LookedAtView,
    NeedsYouCase,
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouSession,
    Stalls,
)
from amoeba.operations.shown_commands import (
    answer_case_command,
    carry_stop_command,
    dismiss_case_command,
    take_recommendation_command,
)
from amoeba.operations.writing import writing_to
from amoeba.store.case_list import (
    EndedCase,
    LookedAt,
    WaitingCase,
    ended_while_waiting,
    looked_at,
    waiting_cases,
    with_order_not_allowed,
)
from amoeba.store.case_sessions import conversation_of, live_session_of
from amoeba.store.case_values import (
    MANDATE_REASONS,
    NOT_JUDGED_REASONS,
    CaseClosedReason,
    CaseNeeds,
    CaseReason,
)
from amoeba.store.mandate_waits import mandate_stalled_by
from amoeba.store.session_reports import waiting_live_sessions
from amoeba.store.vocabulary import Door

if TYPE_CHECKING:
    from amoeba.config.user_config import UserConfig
    from amoeba.operations.needs_you_members import ShownMembers
    from amoeba.store.mandate_rows import Mandate
    from amoeba.store.models import Session, SessionReport
    from amoeba.store.store import Transaction

#: Where a case is listed, by what the judge says it needs; every other is a choice.
_PART_OF_NEED: Final = {
    CaseNeeds.RELEASE: NeedsYouPart.RELEASE,
    CaseNeeds.BY_HAND: NeedsYouPart.BY_HAND,
}


@dataclass(frozen=True)
class _Read:
    """One read of the list, and what is asked of every entry in it."""

    transaction: Transaction
    now: datetime
    stale_seconds: float
    hub_door_version: int
    members: ShownMembers


def case_and_session_entries(
    transaction: Transaction,
    config: UserConfig,
    now: datetime,
    members: ShownMembers,
    hub_door_version: int,
) -> list[NeedsYouEntry]:
    """Each case that asks the PM something, and each waiting session that no case
    stands for, in no order."""
    read = _Read(
        transaction, now, config.session_stale_seconds, hub_door_version, members
    )
    cases = waiting_cases(transaction, now)
    waiting = waiting_live_sessions(transaction, now, read.stale_seconds)
    listed = [case for case in cases if case.needs is not CaseNeeds.NOTHING]
    return [
        *_case_entries(read, listed, {session.session_id for session, _ in waiting}),
        *_session_entries(read, cases, waiting),
    ]


# --- cases --------------------------------------------------------------------


def _case_entries(
    read: _Read, cases: list[WaitingCase], waiting: set[str]
) -> list[NeedsYouEntry]:
    look_ups = looked_at(read.transaction, [case.case_id for case in cases])
    withheld = [each.case_id for each in cases if each.reason is CaseReason.NO_GRANT]
    releases = with_order_not_allowed(
        read.transaction, withheld, GuardedAction.RELEASE.value
    )
    return [
        _case_entry(
            read,
            case,
            _part_of_case(case, releases),
            look_ups.get(case.case_id, ()),
            waiting,
        )
        for case in cases
    ]


def _part_of_case(case: WaitingCase, releases: frozenset[int]) -> NeedsYouPart:
    """A release is ready when the judge says so, or when its decision to make one was
    withheld for want of the PM's word."""
    if case.case_id in releases:
        return NeedsYouPart.RELEASE
    if case.needs is None:
        return NeedsYouPart.DECIDE
    return _PART_OF_NEED.get(case.needs, NeedsYouPart.DECIDE)


def _case_entry(
    read: _Read,
    case: WaitingCase,
    part: NeedsYouPart,
    look_ups: tuple[LookedAt, ...],
    waiting: set[str],
) -> NeedsYouEntry:
    session = live_session_of(
        read.transaction, case.conversation_id, read.now, read.stale_seconds
    )
    session_waits = session is not None and session.session_id in waiting
    member = None if case.member_id is None else read.members.of(case.member_id)
    shown = _case(case, look_ups, session, read.hub_door_version)
    mandate = mandate_stalled_by(read.transaction, case, read.now)
    if mandate is not None:
        shown = shown.model_copy(
            update={"mandate": mandate_shown(read.transaction, mandate)}
        )
    start_again = start_again_commands(mandate)
    return NeedsYouEntry(
        kind=NeedsYouKind.CASE,
        part=part,
        stalls=_stalls(mandate, session_waits=session_waits),
        since=case.since,
        member=None if member is None else member.name,
        programs=() if member is None else member.programs,
        machine=case.machine,
        text=case.question or case.asked,
        commands=(*start_again, *_commands(shown)),
        run_on=case.machine if start_again else None,
        case=shown,
    )


def _stalls(mandate: Mandate | None, *, session_waits: bool) -> Stalls:
    if mandate is not None:
        return Stalls.MANDATE
    return Stalls.SESSION if session_waits else Stalls.NONE


def _commands(case: NeedsYouCase) -> tuple[str, ...]:
    """What answers or closes the case, from any machine. One about a mandate is
    answered on the page alone, and one that a mandate waits for closes unanswered only
    when that ends (325, D7)."""
    close = (
        dismiss_case_command(case.case)
        if case.mandate is None
        else carry_stop_command(case.mandate.mandate)
    )
    if case.reason in MANDATE_REASONS:
        return (close,)
    taken = (take_recommendation_command(case.case),) if case.can_take else ()
    return (*taken, answer_case_command(case.case), close)


def _case(
    case: WaitingCase,
    look_ups: tuple[LookedAt, ...],
    session: Session | None,
    hub_door_version: int,
) -> NeedsYouCase:
    recommendation = recommendation_of(
        case.reason, decision=case.decision, recommendation=case.recommendation
    )
    left_to_pm = case.reason is CaseReason.LEFT_TO_PM
    return NeedsYouCase(
        case=case.case_id,
        reason=case.reason,
        not_judged=case.reason in NOT_JUDGED_REASONS,
        why=case.decision if left_to_pm else case.detail,
        recommendation=recommendation,
        can_take=recommendation is not None and taken_words(recommendation) is not None,
        looked_at=tuple(
            LookedAtView.model_validate(each, from_attributes=True) for each in look_ups
        ),
        writing=writing_to(session, hub_door_version),
        session=None if session is None else _window(session),
    )


# --- sessions -------------------------------------------------------------------


def _session_entries(
    read: _Read,
    cases: tuple[WaitingCase, ...],
    waiting: tuple[tuple[Session, SessionReport], ...],
) -> list[NeedsYouEntry]:
    in_conversation: dict[str, list[WaitingCase]] = defaultdict(list)
    for case in cases:
        in_conversation[case.conversation_id].append(case)
    entries: list[NeedsYouEntry] = []
    for session, report in waiting:
        part = _part_of_session(read, session.session_id, in_conversation)
        if part is None:
            continue
        member = read.members.of(session.member_id)
        entries.append(
            NeedsYouEntry(
                kind=NeedsYouKind.SESSION,
                part=part,
                stalls=Stalls.SESSION,
                since=report.reported_at,
                member=member.name,
                programs=member.programs,
                machine=report.machine,
                text=report.line,
                commands=(),
                run_on=None,
                session=_window(session),
            )
        )
    return entries


def _part_of_session(
    read: _Read, session_id: str, in_conversation: dict[str, list[WaitingCase]]
) -> NeedsYouPart | None:
    """Where a waiting session is listed; ``None`` when a case stands for it."""
    conversation = conversation_of(read.transaction, session_id)
    if conversation is None or not _is_in(read, session_id, conversation):
        return NeedsYouPart.DECIDE
    cases = in_conversation.get(conversation, [])
    if any(case.needs is not CaseNeeds.NOTHING for case in cases):
        return None
    ended = ended_while_waiting(read.transaction, session_id, conversation, read.now)
    if any(_dealt_with(case) for case in ended):
        return None
    return NeedsYouPart.NO_QUESTION if cases else NeedsYouPart.DECIDE


def _is_in(read: _Read, session_id: str, conversation: str) -> bool:
    """Whether the conversation's cases are this session's: when two sessions named it,
    they are the newer one's."""
    found = live_session_of(
        read.transaction, conversation, read.now, read.stale_seconds
    )
    return found is not None and found.session_id == session_id


def _dealt_with(case: EndedCase) -> bool:
    """Whether the end of the case also ends its session's wait on the PM (D2)."""
    match case.reason:
        case CaseClosedReason.DISMISSED:
            # An agent can dismiss from a terminal: that hides nothing from the PM.
            return case.via is Door.PAGE
        case CaseClosedReason.AGED:
            return case.needs is not CaseNeeds.NOTHING
        case CaseClosedReason.ANSWERED:
            return case.told
        case CaseClosedReason.HE_WROTE:
            # Words typed in the session start a turn, and its next report says so.
            return case.via is Door.PAGE and case.told
        case CaseClosedReason.MOVED_ON:
            return False


def _window(session: Session) -> NeedsYouSession:
    return NeedsYouSession(
        session_id=session.session_id,
        client=session.client,
        directory=session.directory,
    )
