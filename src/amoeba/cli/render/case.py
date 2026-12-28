"""The text of a case Amoeba decided (slice 320): what the agent asked, the decision,
what it rests on and what became of it, each after whose words it is."""

from __future__ import annotations

from datetime import UTC
from typing import Final

from amoeba.cli.render.text import TIME_FORMAT, indented, prose_line
from amoeba.operations.case_models import BasisView, DecidedCase
from amoeba.store.case_values import BasisKind, CaseReason, CaseState

CASES_HEADING: Final = "Decided at the end of a turn"
#: What a person reads for a state.
STATE_WORDS: Final = {
    CaseState.JUDGING: "being judged",
    CaseState.SETTLED: "settled",
    CaseState.FOR_PM: "for you",
    CaseState.CLOSED: "closed",
}
_BASIS_WORDS: Final = {
    BasisKind.STANDING: "standing answer",
    BasisKind.SAID: "your words in said",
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


def _basis(item: BasisView) -> str:
    given = f"{item.given_at.astimezone(UTC):{_DATE_FORMAT}}"
    return f'{_BASIS_WORDS[item.kind]} #{item.number}, given {given}: "{item.text}"'
