"""The three calls ``amoeba stand-in`` makes to record a case (slice 320, D2, D3, D10).

``open_case`` keeps the question and brings the judge's terms, ``settle_case`` keeps
what the judge said, and ``decline_case`` keeps that the agent did not act on a
decision. Each goes to the hub on a joined machine and to the machine's own store on
any other, with one attempt and no retry (``TICK_TIMES``): a hook must not wait on a hub
that is down, and a repeated ``case_open`` would open a second case.

Any failure is one ``NothingDecidedError``. It says why and never holds a text of the
case.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from importlib.metadata import PackageNotFoundError
from typing import Any, Final

from pydantic import ValidationError

from amoeba.config.home import state_layout
from amoeba.look_ups.models import LookUp
from amoeba.operations.errors import stderr_text
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.pm_requests import PmMessage, fresh_user_entries
from amoeba.operations.stand_in import (
    MESSAGE_MAX_CHARS,
    REQUEST_MAX_CHARS,
    StandInError,
    handoff_line,
)
from amoeba.operations.stand_in_decide import Decided
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.model_base import Step, StepModel
from amoeba.operations.steps.models_cases import (
    CASE_DECLINE,
    CASE_OPEN,
    CASE_SETTLE,
    CASE_TEXT_MAX_CHARS,
    SEEN_ENTRIES_MAX,
    CaseCheck,
    CaseOpenReply,
    CaseSettleOutcome,
    CaseVerdict,
)
from amoeba.store.case_values import CaseNeeds, CaseReason
from amoeba.wire.times import TICK_BOUND_SECONDS, TICK_TIMES
from amoeba.wiring import OPERATIONAL_ERRORS, load_config
from amoeba.wiring_door import steps_for
from amoeba.wiring_steps import LastReply

#: How long Claude Code lets the hook run, as ``amoeba init`` writes it.
STAND_IN_TIMEOUT: Final = 120
#: What the hook keeps of that for itself: its start, the prompt and its output.
SPARE_SECONDS: Final = 2.0
#: How far back an entry of the user's counts as one the transcript held already.
#: ``record-said`` stores an entry within about ten seconds of its writing.
SEEN_SECONDS: Final = 60.0


class NothingDecidedError(StandInError):
    """The case could not be recorded, so the hook gives no decision (D3)."""

    def __init__(self, why: str) -> None:
        super().__init__(f"decided nothing: {why}")
        self.why = why


@dataclass(frozen=True)
class HandOff:
    """The end of a turn whose message hands something to the user."""

    conversation: str
    cwd: str
    message: str
    #: The user's messages the judge is shown, oldest first.
    messages: Sequence[PmMessage]
    newest_first: Sequence[str]


def conversation_of(hook_input: dict[str, Any]) -> str:
    """Claude Code's id of the session.

    Raises:
        NothingDecidedError: The hook's input has none, so no case can be recorded.
    """
    session = hook_input.get("session_id")
    if not isinstance(session, str) or not session:
        raise NothingDecidedError("the hook gave no session id")
    return session


def model_seconds(allowed: float, elapsed: float, calls: int = 1) -> float:
    """How long the model may take: ``allowed``, or what is left of the hook's own time
    ``elapsed`` seconds after its start with ``calls`` more to the hub to make."""
    left = STAND_IN_TIMEOUT - elapsed - calls * TICK_BOUND_SECONDS - SPARE_SECONDS
    return max(0.0, min(allowed, left))


def open_case(
    handed: HandOff,
    here: HereCaller | HereNotAProject | None,
    unjudged: CaseReason | None,
) -> CaseOpenReply:
    """Record the question; the case's number, and the judge's terms when there is
    something to judge.

    Raises:
        NothingDecidedError: The case was not recorded, or its reply was lost.
    """
    return run_step(CASE_OPEN, _opening(handed, here, unjudged))


def _opening(
    handed: HandOff,
    here: HereCaller | HereNotAProject | None,
    unjudged: CaseReason | None,
) -> dict[str, object]:
    return {
        "conversation": handed.conversation,
        "here": here,
        "directory": handed.cwd,
        "asked": handoff_line(handed.message) or "",
        "message": handed.message[:MESSAGE_MAX_CHARS],
        "message_cut": len(handed.message) > MESSAGE_MAX_CHARS,
        "requests": tuple(
            # Not a ``ShownRequest`` yet: ``run_step`` validates the whole document.
            {
                "entry_uuid": message.entry_uuid,
                "text": message.words[:REQUEST_MAX_CHARS],
                "cut": len(message.words) > REQUEST_MAX_CHARS,
            }
            for message in handed.messages
        ),
        "seen_entries": _seen_entries(handed),
        "unjudged": unjudged,
    }


def _seen_entries(handed: HandOff) -> tuple[str, ...]:
    """The entries of the user's the transcript held already, oldest first: the shown
    ones, and every one of the last minute, dialog answers included (D5)."""
    not_before = datetime.now(UTC) - timedelta(seconds=SEEN_SECONDS)
    fresh = [
        entry.entry_uuid
        for entry in fresh_user_entries(handed.newest_first, not_before)
    ]
    shown = [message.entry_uuid for message in handed.messages if message.entry_uuid]
    older = [uuid for uuid in shown if uuid not in fresh]
    return tuple([*older, *fresh][-SEEN_ENTRIES_MAX:])


def settle_case(case_id: int, conversation: str, decided: Decided) -> CaseSettleOutcome:
    """Record how a judgement ended.

    Raises:
        NothingDecidedError: It was not recorded, or its reply was lost.
    """
    judgement = decided.judgement
    return _settle(
        case_id,
        conversation,
        decided.verdict,
        judgement.text,
        standing=judgement.standing,
        said=judgement.said,
        cost_usd=decided.cost_usd,
        seconds=decided.seconds,
        look_ups=decided.look_ups,
        rests_on=judgement.look_ups,
        check=decided.check,
        rule=judgement.rule,
        detail=decided.why,
        needs=judgement.needs,
        question=judgement.question,
        recommendation=judgement.recommendation,
    )


def fail_case(case_id: int, conversation: str, failed: StandInError) -> None:
    """Record that there is no judgement, and why.

    Raises:
        NothingDecidedError: It was not recorded, or its reply was lost.
    """
    _settle(
        case_id,
        conversation,
        CaseVerdict.FAILED,
        str(failed),
        cost_usd=failed.cost_usd,
        look_ups=failed.look_ups,
    )


def _settle(  # noqa: PLR0913 - the step's fields
    case_id: int,
    conversation: str,
    verdict: CaseVerdict,
    text: str,
    *,
    cost_usd: float | None,
    look_ups: tuple[LookUp, ...],
    standing: int | None = None,
    said: int | None = None,
    seconds: float | None = None,
    rests_on: tuple[int, ...] = (),
    check: CaseCheck | None = None,
    rule: str | None = None,
    detail: str | None = None,
    needs: CaseNeeds | None = None,
    question: str | None = None,
    recommendation: str | None = None,
) -> CaseSettleOutcome:
    document = {
        "case": case_id,
        "conversation": conversation,
        "verdict": verdict,
        "text": text[:CASE_TEXT_MAX_CHARS],
        "standing": standing,
        "said": said,
        "cost_usd": cost_usd,
        "seconds": seconds,
        "look_ups": look_ups,
        "rests_on": rests_on,
        "check": check,
        "rule": rule,
        "detail": detail,
        "needs": needs,
        "question": question,
        "recommendation": recommendation,
    }
    return run_step(CASE_SETTLE, document).outcome


def decline_case(case_id: int, conversation: str, message: str) -> None:
    """Record that the agent did not act on the decision of ``case_id``. A case that is
    not settled any more is left as it is.

    Raises:
        NothingDecidedError: It was not recorded, or its reply was lost.
    """
    document = {
        "case": case_id,
        "conversation": conversation,
        "message": message[:CASE_TEXT_MAX_CHARS],
    }
    run_step(CASE_DECLINE, document)


def run_step[Request: StepModel, Reply: StepModel](
    step: Step[Request, Reply], document: Mapping[str, object]
) -> Reply:
    """One call of ``step``, one attempt. The steps are opened for this call alone, so
    the machine's own store is not held while the model is asked.

    Raises:
        NothingDecidedError: It was not made, or its reply was lost.
    """
    try:
        request = step.request.model_validate(document)
    except ValidationError as error:
        # The fields' names and what is wrong with each: never what they hold.
        wrong = "; ".join(
            f"{'.'.join(str(part) for part in problem['loc']) or 'the request'}: "
            f"{problem['msg']}"
            for problem in error.errors(include_input=False)
        )
        raise NothingDecidedError(f"the request cannot be sent: {wrong}") from error
    try:
        with steps_for(state_layout(), LastReply(), load_config, TICK_TIMES) as steps:
            return steps.run(step, request)
    except (
        *OPERATIONAL_ERRORS,
        StepDocumentError,
        PackageNotFoundError,  # no install record to choose the default home by
    ) as error:
        raise NothingDecidedError(" ".join(stderr_text(error).split())) from error
