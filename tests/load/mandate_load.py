"""The sessions that carry on with an initiative, in the door load case (slice 325,
12.1): the mandates the store holds, and what a carrying session's hook does at the end
of each turn. It looks at its mandate, and then says that the plan shows its step done,
so the hub ends that step and claims the next: the most that ``mandate_next`` writes.
Every text is of the greatest length, and each mandate has steps behind it.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterable
from datetime import UTC, datetime, timedelta
from typing import Any, Final

from hub_fixture import FIRST, FixtureHub
from operations.plan_reports import (
    broken_down,
    designed,
    finished,
    plan_of,
    untouched,
)
from store.mandate_support import another, given, held, insert_row, step_row

from amoeba.client.call import call
from amoeba.operations.mandate_outcomes import Rest
from amoeba.operations.mandate_parts import CONDITION_MAX_CHARS, CONDITIONS_MAX
from amoeba.operations.mandate_plan import PHASES, PlanReport, PlanSlice
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.operations.steps.models_mandates import (
    AGENT_SAID_MAX_CHARS,
    MANDATE_LOOK,
    MANDATE_NEXT,
    CarriedMandate,
    NextOutcome,
)
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from amoeba.store.mandate_ends import Hold
from amoeba.store.mandate_rows import MandateStop, MandateTerms
from amoeba.store.mandate_values import HoldReason, StepState
from amoeba.store.store import Store, Transaction
from amoeba.wire.times import TICK_TIMES
from load.door_load_support import (
    MAX_CALL_SECONDS,
    SESSION_LOAD_SECONDS,
    SESSIONS,
    SessionRun,
    client_of,
    session_member,
    wait_for_first_tick,
)
from load.window_load import (
    ASKING_SESSIONS,
    FIRST_ASKING,
    TOLD_SESSIONS,
    window_conversation,
)

#: The sessions that carry a mandate: the read one (``page_readers``), whose page shows
#: it, and those that wait on nobody, since a mandate waits for what its session asked.
CARRYING: Final = (0, *range(FIRST_ASKING + ASKING_SESSIONS + TOLD_SESSIONS, SESSIONS))
#: The mandates that are held, each an entry of ``needs_you``.
HELD_MANDATES: Final = 10
CARRIED_INITIATIVE: Final = 100
HELD_INITIATIVE: Final = 200
#: More slices than any initiative of ours has, and how many steps a mandate took.
PLAN_SLICES: Final = 40
STEPS_BEHIND: Final = 60
#: The stops, one before each phase of the last slices, which no load reaches.
STOPPED_SLICES: Final = 10
#: One end of a turn for each carrying session as often as this.
TURN_PERIOD_SECONDS: Final = 5.0
CALLS_PER_TURN: Final = 2
_KEPT: Final = timedelta(days=30)


def carried_terms(
    number: int, member: str, initiative: int, conversation: str
) -> MandateTerms:
    """The terms of the ``number``-th mandate, from 1, as long as they can be."""
    last = initiative + PLAN_SLICES
    return another(
        member_id=member,
        initiative=initiative,
        directory=f"/work/{member}",
        machine=FIRST,
        conversation_id=conversation,
        stops=tuple(
            MandateStop(slice_number, phase)
            for slice_number in range(last - STOPPED_SLICES, last)
            for phase in PHASES
        ),
        conditions=("c" * CONDITION_MAX_CHARS,) * CONDITIONS_MAX,
        # A record gives one mandate. None of the load's own has such a number.
        said_ids=(1_000_000 + number,),
        words="w" * SAID_TEXT_MAX_CHARS,
    )


def seed_mandate(transaction: Transaction, terms: MandateTerms, now: datetime) -> int:
    """A standing mandate with ``STEPS_BEHIND``, the last of them claimed."""
    mandate = given(transaction, terms, now=now, closes_at=now + _KEPT).mandate_id
    for done in range(STEPS_BEHIND):
        slices, phase = divmod(done, len(PHASES))
        last = done == STEPS_BEHIND - 1
        insert_row(
            transaction,
            "mandate_steps",
            step_row(
                mandate,
                StepState.CLAIMED if last else StepState.DONE,
                slice=terms.initiative + slices,
                phase=PHASES[phase].value,
                run_id=seeded_run(mandate, done),
            ),
            owner=str(transaction.owner_for("mandate_steps")),
        )
    return mandate


def seeded_run(mandate: int, done: int = STEPS_BEHIND - 1) -> str:
    """The run of a seeded step; the claimed one's unless one before it is meant."""
    return f"amoeba-m{mandate}-step-{done}"


def seed_mandates(store: Store) -> None:
    """One for each of ``CARRYING``, and ``HELD_MANDATES`` of sessions that are gone."""
    now = datetime.now(UTC)
    with store.write() as transaction:
        for number, session in enumerate(CARRYING, start=1):
            terms = carried_terms(
                number,
                session_member(session),
                CARRIED_INITIATIVE,
                window_conversation(session),
            )
            seed_mandate(transaction, terms, now)
        for number in range(HELD_MANDATES):
            terms = carried_terms(
                len(CARRYING) + 1 + number,
                session_member(number),
                HELD_INITIATIVE,
                f"load-held-{number}",
            )
            mandate = given(transaction, terms, now=now, closes_at=now + _KEPT)
            why = Hold(
                HoldReason.STOP,
                "q" * REPORT_LINE_MAX_CHARS,
                "r" * REPORT_LINE_MAX_CHARS,
                detail=f"{HELD_INITIATIVE + PLAN_SLICES - 1}:design",
            )
            held(transaction, mandate, why, now=now, closes_at=now + _KEPT)


def plan_after(done: int, initiative: int) -> PlanReport:
    """The plan when its first ``done`` steps, each slice end to end, are done."""
    return plan_of(
        *(
            _slice_after(done - at * len(PHASES), initiative + at)
            for at in range(PLAN_SLICES)
        ),
        initiative=initiative,
    )


def _slice_after(done: int, number: int) -> PlanSlice:
    if done >= len(PHASES):
        return finished(number)
    return {1: designed, 2: broken_down}.get(done, untouched)(number)


def next_document(carried: CarriedMandate) -> dict[str, Any]:
    """What the hook sends after that look when the plan shows the step done and the
    user's words on the page are about other work."""
    step = carried.mandate.step
    assert step is not None
    page = max(
        (words.record.id for words in carried.page_words),
        default=carried.read.page_said,
    )
    initiative = carried.mandate.parts.initiative
    return {
        "conversation": carried.mandate.conversation,
        "mandate": carried.mandate.mandate,
        "plan": plan_after(step.number, initiative).model_dump(mode="json"),
        "reading": {"says": "neither", "words": None},
        "read": {"entry": "load-entry", "page_said": page},
        "wrote_after": False,
        "agent_said": "a" * AGENT_SAID_MAX_CHARS,
    }


def check_held(entries: Iterable[dict[str, Any]]) -> None:
    """Every mandate that is held is listed, each with its question."""
    questions = [len(each["text"]) for each in entries if is_hold(each)]
    assert questions == [REPORT_LINE_MAX_CHARS] * HELD_MANDATES, questions


def is_hold(entry: dict[str, Any]) -> bool:
    """Whether the entry of ``needs_you`` is a held mandate's question."""
    return entry["case"] is not None and entry["case"]["mandate"] is not None


def turn_bodies(
    hub: FixtureHub, runs: list[SessionRun], stop_at: float, claimed: list[int]
) -> list[Callable[[], list[float]]]:
    """Each carrying session's ends of a turn, one every ``TURN_PERIOD_SECONDS`` until
    ``stop_at``, the sessions in turn within the period; the seconds each call took.
    ``claimed`` gets the number of each step that was claimed. The plan is read in no
    time, so the two calls come as close as they can."""

    def ending(place: int, session: int) -> Callable[[], list[float]]:
        def turns() -> list[float]:
            client, cert = client_of(hub, FIRST)
            times: list[float] = []

            def timed_step(name: str, document: dict[str, Any]) -> dict[str, Any]:
                began = time.monotonic()
                reply = call(client, cert, name, document, TICK_TIMES)
                times.append(time.monotonic() - began)
                return reply

            wait_for_first_tick(runs[session], stop_at)
            time.sleep(TURN_PERIOD_SECONDS * place / len(CARRYING))
            due = time.monotonic()
            looking = {"conversation": window_conversation(session)}
            while time.monotonic() < stop_at:
                looked = timed_step(MANDATE_LOOK.name, looking)
                carried = CarriedMandate.model_validate(looked["carried"])
                said = timed_step(MANDATE_NEXT.name, next_document(carried))
                if said["outcome"] == NextOutcome.STEP:
                    claimed.append(said["step"]["number"])
                else:
                    # The page wrote to the session between the two calls.
                    assert said["rest"] == Rest.NOT_NOW, said["rest"]
                due += TURN_PERIOD_SECONDS
                time.sleep(max(0.0, due - time.monotonic()))
            return times

        return turns

    return [ending(place, session) for place, session in enumerate(CARRYING)]


def hold_turn_bounds(took: list[float], claimed: list[int]) -> None:
    """No call was slow, the sessions kept ending turns, and steps were claimed."""
    turns = len(CARRYING) * SESSION_LOAD_SECONDS / TURN_PERIOD_SECONDS
    assert len(took) >= CALLS_PER_TURN * turns / 2
    assert max(took) < MAX_CALL_SECONDS
    assert len(claimed) >= turns / 4, claimed
    assert min(claimed) > STEPS_BEHIND
