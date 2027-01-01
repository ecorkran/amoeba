"""Carrying on with an initiative at the end of a turn (slice 325, D5, D6 and D8).

The hub says whether the session carries a mandate. With one, the machine reads the
initiative's plan and its runs, and a model reads what the user wrote since the last
look, side by side and beside the judge when there is one. ``mandate_next`` takes both,
and a step that the hub claims is what the session is told to do next.

Each call to the hub is made once, as those of a case are. Nothing is kept here: what
one end of a turn did not get done, the next one does.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Iterable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from types import TracebackType
from typing import Any, Final, Self

from amoeba.cli.stand_in_case import (
    NothingDecidedError,
    conversation_of,
    model_seconds,
    run_step,
)
from amoeba.cli.stand_in_input import closing_message, transcript_path
from amoeba.operations.check_input import TypedWords
from amoeba.operations.mandate_models import MandateView
from amoeba.operations.mandate_outcomes import Reading, WordsSay
from amoeba.operations.mandate_plan import PlanReport, Step
from amoeba.operations.mandate_since import WordsSince, words_since, wrote_since
from amoeba.operations.mandate_texts import GivenStep, report_line, step_text
from amoeba.operations.mandate_words import WordsLimits, read_since
from amoeba.operations.plan_look import read_plan
from amoeba.operations.pm_requests import newest_lines
from amoeba.operations.stand_in import StandInError
from amoeba.operations.step_command import step_command
from amoeba.operations.steps.models_mandates import (
    AGENT_SAID_MAX_CHARS,
    MANDATE_LOOK,
    MANDATE_NEXT,
    CarriedMandate,
    MandateNextReply,
    StepToDo,
)
from amoeba.operations.stoppable_run import run_until
from amoeba.operations.turn_decisions import was_given_a_step
from amoeba.upstream.context_forge.cli_call import CfRun

_NS_PER_SECOND: Final = 1_000_000_000
_FAILED: Final = Reading(says=WordsSay.FAILED)


class CarryingFailedError(StandInError):
    """The session got no next step, and not because there was none."""

    def __init__(self, why: str) -> None:
        super().__init__(
            f"could not carry on: {why}. The next end of a turn tries again"
        )


@dataclass(frozen=True)
class NextStep:
    """A claimed step."""

    #: What the agent is told.
    reason: str
    #: What the session's report says while it does the step.
    report_line: str


@dataclass(frozen=True)
class _Look:
    """A mandate with what is being read for its next step."""

    carried: CarriedMandate
    plan: Future[PlanReport]
    since: WordsSince
    #: ``None`` when the user wrote nothing.
    reading: Future[Reading] | None


class Carrying:
    """One end of a turn. Leaving it stops what it still reads."""

    def __init__(
        self,
        hook_input: dict[str, Any],
        started_ns: int,
        runs_until: Callable[[threading.Event], CfRun] = run_until,
    ) -> None:
        self._hook_input = hook_input
        self._transcript = transcript_path(hook_input)
        self._started_ns = started_ns
        self._stopped = threading.Event()
        self._run = runs_until(self._stopped)
        self._pool = ThreadPoolExecutor(max_workers=2)
        self._asked = False
        self._look: _Look | None = None

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self._stopped.set()
        self._pool.shutdown(cancel_futures=True)

    def begin(self, carried: CarriedMandate | None, calls: int) -> None:
        """Start to read what the next step of ``carried`` needs, with ``calls`` more to
        the hub to make after it; ``None`` when the session carries no mandate."""
        self._asked = True
        if carried is None:
            return
        elapsed = (time.monotonic_ns() - self._started_ns) / _NS_PER_SECOND
        seconds = model_seconds(carried.limits.seconds, elapsed, calls)
        since = words_since(self._lines(), carried)
        # With no transcript it cannot be told whether they typed something.
        unknown = since.unreadable or self._transcript is None
        self._look = _Look(
            carried=carried,
            plan=self._pool.submit(read_plan, carried.mandate, seconds, self._run),
            since=since,
            reading=(
                self._pool.submit(self._read, carried, since.typed, seconds)
                if since.typed or unknown
                else None
            ),
        )

    def next_step(self) -> NextStep | None:
        """The step that the session is to do now; ``None`` when there is none for it,
        whatever the reason: the hub has it, and has asked the user what is theirs.

        Raises:
            CarryingFailedError: The hub could not be asked. Of a session that never had
                a step that is said only when the look at its mandate went well: any
                other session carries none.
        """
        if not self._asked and not self._ask():
            return None
        look = self._look
        if look is None:
            return None
        try:
            reply = run_step(MANDATE_NEXT, self._next_document(look))
        except NothingDecidedError as error:
            raise CarryingFailedError(error.why) from error
        return _given(reply)

    def _ask(self) -> bool:
        """Ask the hub for the session's mandate, and begin with it. Whether that could
        be done."""
        try:
            document = {"conversation": conversation_of(self._hook_input)}
            reply = run_step(MANDATE_LOOK, document)
        except NothingDecidedError as error:
            if was_given_a_step(self._lines()):
                raise CarryingFailedError(error.why) from error
            return False  # as far as is known it carries none, so there is no news
        self.begin(reply.carried, calls=1)
        return True

    def _next_document(self, look: _Look) -> dict[str, object]:
        plan = look.plan.result()
        reading = None if look.reading is None else look.reading.result()
        seen = look.since.seen
        return {
            "conversation": conversation_of(self._hook_input),
            "mandate": look.carried.mandate.mandate,
            "plan": plan,
            "reading": reading,
            "read": seen,
            # Read last, so that it holds what they typed while the models worked.
            "wrote_after": wrote_since(self._lines(), seen.entry),
            "agent_said": self._agent_said(),
        }

    def _agent_said(self) -> str | None:
        return closing_message(self._hook_input).strip()[:AGENT_SAID_MAX_CHARS] or None

    def _read(
        self, carried: CarriedMandate, typed: tuple[TypedWords, ...], seconds: float
    ) -> Reading:
        """What their words say about the mandate; a failure is an answer too."""
        if not typed or self._transcript is None:
            return _FAILED
        mandate, limits = carried.mandate, carried.limits
        try:
            return read_since(
                mandate.parts,
                mandate.words,
                None if mandate.hold is None else mandate.hold.question,
                typed,
                WordsLimits(limits.model, seconds, limits.max_cost_usd),
                stopped=self._stopped,
            )
        except StandInError:
            # They count as unread, and the mandate is held for it.
            return _FAILED

    def _lines(self) -> Iterable[str]:
        """The transcript as it is now, newest first."""
        return () if self._transcript is None else newest_lines(self._transcript)


def _given(reply: MandateNextReply) -> NextStep | None:
    if reply.step is None:
        return None
    if reply.mandate is None:
        raise AssertionError("a step is of a mandate")
    return NextStep(
        reason=step_text(_step_of(reply.mandate, reply.step)),
        report_line=report_line(
            reply.mandate.parts.initiative, Step(reply.step.slice, reply.step.phase)
        ),
    )


def _step_of(mandate: MandateView, step: StepToDo) -> GivenStep:
    return GivenStep(
        mandate_id=mandate.mandate,
        parts=mandate.parts,
        said=mandate.said,
        words=mandate.words,
        step=Step(step.slice, step.phase),
        number=step.number,
        run_id=step.run_id,
        directory=mandate.directory,
        command=step_command(step),
    )
