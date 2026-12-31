"""The text of a case Amoeba decided (slice 320): what the agent asked, the decision,
what it rests on and what became of it, each after whose words it is."""

from __future__ import annotations

from datetime import UTC
from typing import Final

from amoeba.cli.render.text import TIME_FORMAT, indented, prose_line
from amoeba.operations.case_models import BasisView, CaseClosing, DecidedCase
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    BasisKind,
    CaseClosedReason,
    CaseReason,
    CaseState,
)
from amoeba.store.vocabulary import Door

CASES_HEADING: Final = "Decided at the end of a turn"
#: What a person reads for a state.
STATE_WORDS: Final = {
    CaseState.JUDGING: "being judged",
    CaseState.SETTLED: "settled",
    CaseState.FOR_PM: "for you",
    CaseState.CLOSED: "closed",
}
#: Why a case is the user's.
REASON_WORDS: Final = {
    CaseReason.LEFT_TO_PM: "Amoeba left it to you",
    CaseReason.DECLINED: "the agent did not act on the decision",
    CaseReason.MODEL_FAILED: "the model call failed",
    CaseReason.NO_REPLY: "no judgement came back",
    CaseReason.TURN_LIMIT: "the turn was sent back as often as it may be",
    CaseReason.OTHER_HOOK: "another hook sent the turn back",
    CaseReason.MEMBER_UNKNOWN: "cf failed, so its member is not known",
    CaseReason.DECISIONS_STOPPED: "decisions are switched off",
    CaseReason.NO_GRANT: "it orders something that no words of yours allow",
    CaseReason.UNCLEAR: "the check could not tell what the decision orders",
    CaseReason.CHECK_FAILED: "the check of the decision failed",
    CaseReason.MANDATE_HELD: "carrying on has stopped",
    CaseReason.MANDATE_ENDED: "carrying on has ended",
}
#: What an answer that is not the user's recorded words is called (324, D5).
ANSWERED_WORDS: Final = {
    Door.CLI: "answered from a terminal",
    Door.MCP: "answered over MCP",
}
#: Before the reason of a case with no verdict, or whose decision was not checked.
NOT_JUDGED: Final = "not judged"
#: What a kind that names something is called, before its number or its path.
_BASIS_WORDS: Final = {
    BasisKind.STANDING: "standing answer",
    BasisKind.SAID: "your words in said",
    BasisKind.LOOK_UP: "look-up",
    BasisKind.RULE: "the rules file",
    BasisKind.MANDATE: "mandate",
}
_GAP: Final = "   "
_DATE_FORMAT: Final = "%Y-%m-%d"
#: The labels, each as wide as the widest, so that the texts line up.
_ASKED: Final = "the agent asked: "
_DECIDED: Final = "Amoeba decided:  "
_RESTS_ON: Final = "rests on:        "
_DECLINED: Final = "agent declined:  "


def decided_case_lines(case: DecidedCase) -> list[str]:
    place = case.directory if case.member is None else case.member.name
    head = _GAP.join(
        (
            f"case {case.case}",
            f"{case.decided_at.astimezone(UTC):{TIME_FORMAT}} UTC",
            place,
            f"on {case.machine}",
            STATE_WORDS[case.state],
        )
    )
    lines = [
        head,
        prose_line(indented(_ASKED), case.asked),
        prose_line(indented(_DECIDED), case.decision),
        *(prose_line(indented(_RESTS_ON), _basis(item)) for item in case.based_on),
    ]
    if case.reason is CaseReason.DECLINED:
        lines.append(prose_line(indented(_DECLINED), case.detail or ""))
    return lines


def reason_text(reason: CaseReason) -> str:
    """Why a case is the user's, in words, and that it was not judged if so."""
    words = REASON_WORDS[reason]
    return f"{NOT_JUDGED}: {words}" if reason in NOT_JUDGED_REASONS else words


def closing_label(closing: CaseClosing) -> str:
    """What the words that closed a case are: the user's own only with a record."""
    if closing.said is not None:
        return "your words"
    if closing.reason is CaseClosedReason.ANSWERED and closing.via is not None:
        return ANSWERED_WORDS[closing.via]
    return "reason given"


def _basis(item: BasisView) -> str:
    if item.kind is BasisKind.JUDGMENT:
        return item.text  # Amoeba's own words, so nothing is quoted
    words = _BASIS_WORDS[item.kind]
    if item.kind is BasisKind.RULE:
        named = f"{words} {item.path}"
        return f'{named}: "{item.text}"' if item.text else named
    given = f"{item.given_at.astimezone(UTC):{_DATE_FORMAT}}"
    return f'{words} #{item.number}, given {given}: "{item.text}"'
