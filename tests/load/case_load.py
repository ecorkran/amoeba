"""The cases in the door load case (slice 320, 11.3): the ones the store holds, the
page's read of them, and each session's hook, which opens and settles one every five
seconds beside the session's ticks. Every text is of the greatest length. Each decision
has as many look-ups as it may, and in one session as many orders (``orders_load``,
slice 323).
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any, Final

from hub_fixture import FIRST, FixtureHub
from operations.case_steps_support import check_document
from store.activity_cases import add_case

from amoeba.client.call import call
from amoeba.look_ups.models import (
    FACT_MAX_CHARS,
    KEPT_ANSWER_MAX_CHARS,
    LOOK_UPS_MAX,
    LookUp,
    LookUpName,
)
from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.operations.grants import ORDERS_MAX
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.operations.stand_in import (
    MESSAGE_MAX_CHARS,
    PM_REQUESTS_SHOWN,
    REQUEST_MAX_CHARS,
)
from amoeba.operations.steps.models_cases import (
    CASE_OPEN,
    CASE_SETTLE,
    CASE_TEXT_MAX_CHARS,
)
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_values import CaseNeeds, CaseState
from amoeba.store.decisions import advance_markers
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store
from amoeba.store.vocabulary import ActivityKind
from amoeba.wire.times import TICK_TIMES
from load.door_load_support import (
    MAX_CALL_SECONDS,
    OLD_START,
    SESSION_LOAD_SECONDS,
    SESSIONS,
    SessionRun,
    client_of,
    session_member,
    wait_for_first_tick,
)
from load.mandate_load import check_held, is_hold
from load.orders_load import (
    FULL_SESSION,
    SETTLED_IN_SESSION,
    USUAL_ORDERS,
    next_orders,
    seed_ordering_session,
)
from load.window_load import asking_conversation

STORED_CASES: Final = 5_000
#: Every second one was decided.
DECIDED_EVERY: Final = 2
#: The newest of the others wait on the user: many weeks of a list nobody clears. A
#: live session stands behind some (``window_load``, slice 324).
WAITING_CASES: Final = 200
DECIDED_CASES: Final = STORED_CASES // 2
#: Those of them the user has marked read.
READ_CASES: Final = 500
UNREAD_CASES: Final = DECIDED_CASES - READ_CASES
#: One case a session, as often as this.
CASE_PERIOD_SECONDS: Final = 5.0
CALLS_PER_CASE: Final = 2
CASES_DOCUMENT: Final[dict[str, object]] = {"kind": ActivityKind.CASE.value}

_MESSAGE: Final = "m" * MESSAGE_MAX_CHARS
_TEXT: Final = "d" * CASE_TEXT_MAX_CHARS
#: As many as a judgement may make, each with an answer as long as a case keeps.
LOOK_UPS: Final = tuple(
    LookUp(
        number=number,
        name=LookUpName.SEARCH_FILES,
        arguments={"text": "t" * 1_000, "directory": "src"},
        known=True,
        fact="f" * FACT_MAX_CHARS,
        answer="a" * KEPT_ANSWER_MAX_CHARS,
        cut=True,
        seconds=1.25,
    )
    for number in range(1, LOOK_UPS_MAX + 1)
)
#: The same as a request has them, and the numbers a decision that rests on all cites.
SENT_LOOK_UPS: Final = [look_up.model_dump(mode="json") for look_up in LOOK_UPS]
CITED_LOOK_UPS: Final = [look_up.number for look_up in LOOK_UPS]


def _conversation(number: int) -> str:
    return f"load-conversation-{number}"


def _state(number: int) -> CaseState:
    """The state of the stored case ``number``, from 0."""
    if number % DECIDED_EVERY == 0:
        return CaseState.SETTLED
    waits = number >= STORED_CASES - DECIDED_EVERY * WAITING_CASES
    return CaseState.FOR_PM if waits else CaseState.CLOSED


def seed_cases(store: Store) -> list[tuple[int, ...]]:
    """``STORED_CASES`` from ``OLD_START`` on, none of which ends or expires in the
    load, and the marker with ``READ_CASES`` of the decided ones below it. Then the
    settled cases of each session of the load; for each, the numbers of the user's
    words that allow what it orders."""
    now = datetime.now(UTC)
    requests = json.dumps(_requests())
    look_ups = encode_look_ups(LOOK_UPS)
    decided = waiting = 0
    with store.write() as transaction:
        for number in range(STORED_CASES):
            state = _state(number)
            opened = OLD_START + timedelta(minutes=number)
            judged = opened + timedelta(seconds=20)
            more: dict[str, object] = {}
            asking: str | None = None
            if state is CaseState.SETTLED:
                decided += 1
                more = {"decision_no": decided}
            elif state is CaseState.FOR_PM:
                more = {
                    "needs": CaseNeeds.DECISION.value,
                    "question": "q" * REPORT_LINE_MAX_CHARS,
                    "recommendation": _TEXT,
                }
                asking = asking_conversation(waiting)
                waiting += 1
            add_case(
                transaction,
                state,
                opened,
                member=session_member(number),
                machine=FIRST,
                conversation=asking or f"load-stored-{number}",
                changed_at=judged,
                judge_by=judged,
                closes_at=now + timedelta(days=7),
                expires_at=now + timedelta(days=30),
                judged_at=encode_timestamp(judged),
                message=_MESSAGE,
                requests=requests,
                decision=_TEXT,
                look_ups=look_ups,
                **more,
            )
    assert (decided, waiting) == (DECIDED_CASES, WAITING_CASES)
    advance_markers(store, cases_through=READ_CASES)
    return [
        seed_ordering_session(
            store,
            _conversation(number),
            session_member(number),
            FIRST,
            DECIDED_CASES + 1 + number * SETTLED_IN_SESSION,
            orders_each=ORDERS_MAX if number == FULL_SESSION else USUAL_ORDERS,
        )
        for number in range(SESSIONS)
    ]


def _requests() -> list[dict[str, object]]:
    return [
        {
            "entry_uuid": f"load-request-{number}",
            "text": "r" * REQUEST_MAX_CHARS,
            "cut": True,
        }
        for number in range(PM_REQUESTS_SHOWN)
    ]


def check_cases(shown: dict[str, Any]) -> None:
    """A whole page of cases, and more to read."""
    assert shown["outcome"] == "listed", shown
    assert {line["kind"] for line in shown["lines"]} == {ActivityKind.CASE.value}
    assert len(shown["lines"]) == ACTIVITY_PAGE_SIZE
    assert shown["next"] is not None


def check_waiting_cases(shown: dict[str, Any]) -> None:
    """``needs_you`` lists every case that waits, each with all that was looked up, and
    every held mandate."""
    listed = [
        (len(each["case"]["looked_at"]), len(each["case"]["recommendation"]))
        for each in shown["entries"]
        if each["kind"] == NeedsYouKind.CASE and not is_hold(each)
    ]
    check_held(shown["entries"])
    assert listed == [(LOOK_UPS_MAX, CASE_TEXT_MAX_CHARS)] * WAITING_CASES


def case_body(
    hub: FixtureHub,
    number: int,
    run: SessionRun,
    stop_at: float,
    records: tuple[int, ...],
) -> Callable[[], list[float]]:
    """Session ``number``'s cases, one opened and settled every ``CASE_PERIOD_SECONDS``
    until ``stop_at``; the seconds each call took. The sessions take turns within the
    period: agents do not all end a turn at once, and a hub that gets every case in the
    second in which all else starts measures the machine it runs on. ``records`` are
    the session's words that allow what each decision orders. The model takes no time,
    so the two writes of a case come as close as they can."""
    member = session_member(number)
    conversation = _conversation(number)
    opening: dict[str, object] = {
        "conversation": conversation,
        "here": {"project_id": member},
        "directory": f"/work/{member}",
        "asked": "Want me to go on?",
        "message": _MESSAGE,
        "message_cut": True,
        "requests": _requests(),
        "seen_entries": [],
        "unjudged": None,
    }

    def judging() -> list[float]:
        client, cert = client_of(hub, FIRST)
        times: list[float] = []

        def timed_step(name: str, document: dict[str, object]) -> dict[str, Any]:
            began = time.monotonic()
            reply = call(client, cert, name, document, TICK_TIMES)
            times.append(time.monotonic() - began)
            return reply

        wait_for_first_tick(run, stop_at)
        time.sleep(CASE_PERIOD_SECONDS * number / SESSIONS)
        due = time.monotonic()
        while time.monotonic() < stop_at:
            orders = next_orders(records, len(times) // CALLS_PER_CASE)
            opened = timed_step(CASE_OPEN.name, opening)
            assert opened["terms"] is not None, opened
            settled = timed_step(
                CASE_SETTLE.name,
                {
                    "case": opened["case"],
                    "conversation": conversation,
                    "verdict": "settled",
                    "text": _TEXT,
                    "standing": None,
                    "said": None,
                    "needs": None,
                    "question": None,
                    "recommendation": None,
                    "cost_usd": 0.02,
                    "seconds": 7.5,
                    "look_ups": SENT_LOOK_UPS,
                    "rests_on": CITED_LOOK_UPS,
                    "check": check_document(*orders),
                    "rule": None,
                    "detail": None,
                },
            )
            assert settled["outcome"] == "settled", settled
            due += CASE_PERIOD_SECONDS
            time.sleep(max(0.0, due - time.monotonic()))
        return times

    return judging


def hold_case_bounds(took: list[float]) -> None:
    """No case call was slow, and the sessions kept making them to the end."""
    expected = CALLS_PER_CASE * SESSIONS * SESSION_LOAD_SECONDS / CASE_PERIOD_SECONDS
    assert len(took) >= expected / 2
    assert max(took) < MAX_CALL_SECONDS
