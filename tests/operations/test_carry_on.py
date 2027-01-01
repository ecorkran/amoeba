"""``carry_on`` (slice 325, D2): what is given, each rejection, and which of them ask
no model. The stubs of ``cf`` and ``claude`` run as processes."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from user_configs import user_config

from amoeba.client.errors import HubUnreachableError
from amoeba.config.user_config import MAX_JUDGE_TURN_SECONDS
from amoeba.operations.carry_on import PLAN_SECONDS
from amoeba.operations.errors import ContextForgeError
from amoeba.operations.mandate_models import (
    END_YOUR_TURN,
    CarryOnOutcome,
    CarryOnRejection,
)
from amoeba.operations.mandate_parts import (
    CONDITION_MAX_CHARS,
    CONDITIONS_MAX,
    STOPS_MAX,
)
from amoeba.operations.mandate_texts import ORDER_QUESTION
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.operations.steps.models import Step, StepModel
from amoeba.operations.store_steps import Steps, Way
from amoeba.store.mandate_ends import end
from amoeba.store.mandate_values import (
    MandateEnd,
    MandateState,
    StepPhase,
    WorkOrder,
)
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from amoeba.wire.times import MCP_CALL_DEADLINE_SECONDS
from amoeba.wiring_carry import carry_on_bound_seconds
from operations.carry_rig import (
    ORDERS_IT,
    SLICES,
    CarryRig,
    cf_in,
    extent_read,
    order_read,
    stop_read,
)
from operations.case_steps_support import CONVERSATION
from operations.message_support import (
    CHECKOUT_PATH,
    RECIPIENT,
    STRANGER,
    open_message_store,
)
from operations.plan_rig import FailsFirst

MARKER = "XQZMARKERXQZ"
HE_SAID = f"Carry on with 100, each slice end to end. {MARKER}"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CarryRig:
    return CarryRig(store, tmp_path, monkeypatch)


# --- what is given -----------------------------------------------------------------


def test_what_he_said_is_given_and_the_agent_ends_its_turn(rig: CarryRig) -> None:
    number = rig.say("entry-1", HE_SAID, question="What now?")

    result = rig.carry_on(number)

    assert (result.outcome, result.next) == (CarryOnOutcome.GIVEN, END_YOUR_TURN)
    mandate = result.mandate
    assert mandate is not None
    assert (mandate.state, mandate.said, mandate.words) == (
        MandateState.STANDING,
        (number,),
        HE_SAID,
    )
    assert (mandate.conversation, mandate.directory) == (
        CONVERSATION,
        str(CHECKOUT_PATH),
    )
    assert (mandate.steps_left, mandate.given_via) == (9, Door.MCP)
    assert "| What now?" in rig.prompt
    assert "Substrate" in rig.prompt


def test_the_model_is_not_told_what_the_agent_recorded(rig: CarryRig) -> None:
    rig.carry_on(
        rig.say("entry-1", HE_SAID), stops=[{"slice": 102}], conditions=["Not on MARS"]
    )

    assert "MARS" not in rig.prompt
    assert "102" not in rig.prompt


def test_another_sessions_agent_gives_it_to_the_session_that_was_told(
    rig: CarryRig,
) -> None:
    """The caller names the number; whose session it is comes from the record."""
    number = rig.say("entry-1", HE_SAID, conversation="another")

    result = rig.carry_on(number)

    assert result.mandate is not None
    assert result.mandate.conversation == "another"


def test_no_order_with_one_slice_left_is_no_question(rig: CarryRig) -> None:
    for number in (100, 101):
        rig.plan.slice(number, status="complete")
    rig.reads(ORDERS_IT)

    result = rig.carry_on(rig.say("entry-1", "carry on with 100"), order=None)

    assert result.mandate is not None
    assert result.mandate.parts.order is WorkOrder.SLICES
    assert result.mandate.steps_left == 3


def test_designs_alone_need_no_order(rig: CarryRig) -> None:
    said = "Do the designs of 100 and 101"
    rig.reads(
        {
            **ORDERS_IT,
            "extent": {
                "through": "design",
                "first_slice": 100,
                "last_slice": 101,
                "words": said,
            },
        }
    )

    result = rig.carry_on(
        rig.say("entry-1", said), order=None, through="design", last_slice=101
    )

    assert result.mandate is not None
    assert (result.mandate.parts.through, result.mandate.steps_left) == (
        StepPhase.DESIGN,
        2,
    )


def test_more_stops_than_he_named_are_kept(rig: CarryRig) -> None:
    result = rig.carry_on(rig.say("entry-1", HE_SAID), stops=[{"slice": 102}])

    assert result.mandate is not None
    assert [stop.slice for stop in result.mandate.parts.stops] == [102]


def test_the_same_call_again_is_unchanged_and_asks_no_model(rig: CarryRig) -> None:
    number = rig.say("entry-1", HE_SAID)
    first = rig.carry_on(number)
    assert rig.times_asked == 1

    again = rig.carry_on(number)

    assert (again.outcome, again.next) == (CarryOnOutcome.UNCHANGED, None)
    assert again.mandate == first.mandate
    assert (rig.times_asked, rig.count_mandates()) == (1, 1)


# --- what the request and the checkout say ------------------------------------------


@pytest.mark.parametrize(
    ("changed", "field", "limit"),
    [
        ({"said": [1, 2, 3, 4]}, "said", "3"),
        (
            {"stops": [{"slice": 100 + n} for n in range(STOPS_MAX + 1)]},
            "stops",
            str(STOPS_MAX),
        ),
        (
            {"conditions": [MARKER] * (CONDITIONS_MAX + 1)},
            "conditions",
            str(CONDITIONS_MAX),
        ),
        (
            {"conditions": [MARKER.ljust(CONDITION_MAX_CHARS + 1, "x")]},
            "conditions",
            str(CONDITION_MAX_CHARS),
        ),
    ],
    ids=["said", "stops", "conditions", "one condition"],
)
def test_more_than_a_mandate_holds_is_malformed_and_names_the_limit(
    rig: CarryRig, changed: dict[str, Any], field: str, limit: str
) -> None:
    result = rig.rejects(1, **changed)

    assert result.rejection is CarryOnRejection.MALFORMED
    (problem,) = result.problems
    assert problem.startswith(field)
    assert limit in problem
    assert MARKER not in problem
    assert rig.plan.cf_calls("list") == []


def test_a_directory_in_no_project_is_no_members(rig: CarryRig) -> None:
    result = rig.rejects(1, project=None)

    assert result.rejection is CarryOnRejection.NOT_A_MEMBER
    assert result.problems == ("No project",)


def test_a_project_that_is_no_member_is_refused_by_the_hub(rig: CarryRig) -> None:
    number = rig.say("entry-1", HE_SAID)

    assert rig.rejection(number, project=STRANGER) is CarryOnRejection.NOT_A_MEMBER
    assert rig.times_asked == 0


def test_cf_that_does_not_answer_fails_the_call(rig: CarryRig) -> None:
    with pytest.raises(ContextForgeError):
        rig.carry_on(1, run=FailsFirst("get", 1))


# --- what the plan says --------------------------------------------------------------


def test_an_initiative_that_is_not_there_names_those_that_are(rig: CarryRig) -> None:
    result = rig.rejects(rig.say("entry-1", HE_SAID), initiative=999)

    assert result.rejection is CarryOnRejection.NO_SUCH_INITIATIVE
    assert "100, 120" in result.problems[0]


def test_an_initiative_with_no_slices_yet_is_refused(rig: CarryRig) -> None:
    number = rig.say("entry-1", HE_SAID)

    assert rig.rejection(number, initiative=120) is CarryOnRejection.NO_SLICE_PLAN


def test_an_entry_with_no_number_is_named(rig: CarryRig) -> None:
    rig.plan.slice(1, "Someday")

    result = rig.rejects(rig.say("entry-1", HE_SAID))

    assert result.rejection is CarryOnRejection.UNNUMBERED_SLICES
    assert "Someday" in result.problems[0]


def test_an_entry_with_no_number_that_is_over_does_not_count(rig: CarryRig) -> None:
    rig.plan.slice(1, "Long ago", status="complete")

    assert rig.carry_on(rig.say("entry-1", HE_SAID)).rejection is None


@pytest.mark.parametrize(
    "changed", [{"stops": [{"slice": 109}]}, {"last_slice": 109}], ids=["stop", "last"]
)
def test_a_slice_that_is_not_there_is_named(
    rig: CarryRig, changed: dict[str, Any]
) -> None:
    result = rig.rejects(rig.say("entry-1", HE_SAID), **changed)

    assert result.rejection is CarryOnRejection.NO_SUCH_SLICE
    assert "no 109; it has 100, 101 and 102" in result.problems[0]


def test_a_plan_that_is_done_leaves_nothing(rig: CarryRig) -> None:
    for number in (100, 101, 102):
        rig.plan.slice(number, status="complete")

    result = rig.rejects(rig.say("entry-1", HE_SAID))

    assert result.rejection is CarryOnRejection.NOTHING_LEFT


@pytest.mark.parametrize("what", ["slices", "initiatives"])
def test_a_read_that_fails_twice_is_unreadable_and_once_is_made_again(
    rig: CarryRig, what: str
) -> None:
    number = rig.say("entry-1", HE_SAID)

    twice = rig.rejects(number, run=cf_in(RECIPIENT, FailsFirst(what, 2)))

    assert twice.rejection is CarryOnRejection.PLAN_UNREADABLE
    assert what in twice.problems[0]
    once = rig.carry_on(number, run=cf_in(RECIPIENT, FailsFirst(what, 1)))
    assert once.outcome is CarryOnOutcome.GIVEN


def test_reading_the_plan_has_a_limit(rig: CarryRig) -> None:
    times = iter([0.0])
    result = rig.rejects(
        rig.say("entry-1", HE_SAID), clock=lambda: next(times, PLAN_SECONDS)
    )

    assert result.rejection is CarryOnRejection.PLAN_UNREADABLE


# --- what the hub says ---------------------------------------------------------------


def test_a_record_that_is_not_there_yet_says_to_try_again(rig: CarryRig) -> None:
    result = rig.rejects(77)

    assert result.rejection is CarryOnRejection.NO_SUCH_RECORD
    assert "try again" in result.problems[0]


def test_words_whose_mandate_was_stopped_are_used(rig: CarryRig) -> None:
    number = rig.say("entry-1", HE_SAID)
    rig.carry_on(number)
    mandate = rig.mandate()
    with rig.store.write() as transaction:
        end(transaction, mandate, MandateEnd.WITHDRAWN, rig.now, door=Door.CLI)

    assert rig.rejection(number) is CarryOnRejection.RECORD_USED
    assert rig.times_asked == 1


def test_a_busy_session_asks_no_model(rig: CarryRig) -> None:
    rig.given(parts={"initiative": 120})

    result = rig.rejects(rig.say("entry-1", HE_SAID))

    assert result.rejection is CarryOnRejection.SESSION_BUSY
    assert rig.times_asked == 0


# --- what his words say --------------------------------------------------------------


def test_an_order_he_must_be_asked_for_asks_no_model(rig: CarryRig) -> None:
    result = rig.rejects(rig.say("entry-1", HE_SAID), order=None)

    assert result.rejection is CarryOnRejection.ORDER_MISSING
    assert ORDER_QUESTION in result.problems[0]
    assert rig.times_asked == 0


def test_an_order_that_only_the_agent_named_is_missing(rig: CarryRig) -> None:
    rig.reads(ORDERS_IT)
    first = rig.say("entry-1", "carry on with 100")

    result = rig.rejects(first)

    assert result.rejection is CarryOnRejection.ORDER_MISSING
    assert ORDER_QUESTION in result.problems[0]
    # His answer is a second record, and the next call names both.
    rig.reads(order_read("slices", "each slice end to end"))
    second = rig.say("entry-2", "each slice end to end", question=ORDER_QUESTION)
    given = rig.carry_on(first, second)
    assert given.mandate is not None
    assert given.mandate.said == (first, second)


@pytest.mark.parametrize(
    ("said", "reads", "changed"),
    [
        ("What is left of 100?", {**ORDERS_IT, "orders_it": False}, {}),
        (
            "carry on with 100, all designs first",
            order_read("phases", "all designs first"),
            {},
        ),
        (
            "carry on with 100 up to 101",
            extent_read("up to 101", last_slice=101),
            {},
        ),
        ("stop before 102", stop_read("stop before 102", 102), {}),
        (
            "stop before 102",
            stop_read("stop before 102", 102),
            {"stops": [{"slice": 102, "phase": "build"}]},
        ),
        ("not if it rains", stop_read("not if it rains", None), {}),
    ],
    ids=["no order", "order", "extent", "stop", "stop later", "condition"],
)
def test_what_is_not_what_he_said_quotes_him(
    rig: CarryRig, said: str, reads: dict[str, object], changed: dict[str, Any]
) -> None:
    rig.reads(reads)

    result = rig.rejects(rig.say("entry-1", said), **changed)

    assert result.rejection is CarryOnRejection.NOT_WHAT_WAS_SAID
    (problem,) = result.problems
    assert problem.startswith("by the user's words ")
    assert problem.rpartition(': "')[2].rstrip('"') in said


@pytest.mark.parametrize("reads", [None, stop_read("words he never wrote", 102)])
def test_a_reading_that_fails_records_nothing_and_quotes_nothing(
    rig: CarryRig, reads: dict[str, object] | None
) -> None:
    rig.reads(reads)
    number = rig.say("entry-1", HE_SAID)

    result = rig.rejects(number)

    assert result.rejection is CarryOnRejection.CHECK_FAILED
    assert MARKER not in result.model_dump_json()
    rig.reads(SLICES)
    assert rig.carry_on(number).outcome is CarryOnOutcome.GIVEN


def test_a_message_that_is_recorded_in_part_asks_no_model_and_says_the_way_out(
    rig: CarryRig,
) -> None:
    """Every call with it would fail alike: a stop may be in the rest."""
    number = rig.say("entry-1", HE_SAID, cut=True)

    result = rig.rejects(number)

    assert (result.rejection, rig.times_asked) == (CarryOnRejection.CHECK_FAILED, 0)
    (problem,) = result.problems
    assert f"({number})" in problem
    assert f"at most {SAID_TEXT_MAX_CHARS} characters" in problem
    assert MARKER not in problem
    shorter = rig.say("entry-2", HE_SAID)
    assert rig.carry_on(shorter).outcome is CarryOnOutcome.GIVEN


# --- the hub cannot be reached, and time ----------------------------------------------


class LosesReply:
    """Steps whose reply to ``name`` is lost, after it was applied or before."""

    way = Way.LOCAL

    def __init__(self, steps: Steps, name: str, *, applied: bool) -> None:
        self._steps = steps
        self._name = name
        self._applied = applied

    def work_waiting(self) -> bool:
        return False

    def run[Request: StepModel, Reply: StepModel](
        self, step: Step[Request, Reply], request: Request
    ) -> Reply:
        lost = step.name == self._name
        if not lost or self._applied:
            reply = self._steps.run(step, request)
            if not lost:
                return reply
        raise HubUnreachableError("the hub does not answer")


@pytest.mark.parametrize(
    ("name", "applied", "again"),
    [
        ("mandate_terms", False, CarryOnOutcome.GIVEN),
        ("mandate_give", False, CarryOnOutcome.GIVEN),
        ("mandate_give", True, CarryOnOutcome.UNCHANGED),
    ],
)
def test_when_the_hub_does_not_answer_the_same_call_again_is_safe(
    rig: CarryRig, name: str, applied: bool, again: CarryOnOutcome
) -> None:
    number = rig.say("entry-1", HE_SAID)

    with pytest.raises(HubUnreachableError):
        rig.carry_on(number, steps=LosesReply(rig.local_steps(), name, applied=applied))

    assert rig.carry_on(number).outcome is again
    assert rig.count_mandates() == 1


def test_the_longest_call_a_config_allows_is_below_the_mcp_deadline() -> None:
    longest = user_config().model_copy(
        update={"judge_turn_seconds": MAX_JUDGE_TURN_SECONDS}
    )

    assert carry_on_bound_seconds(longest) < MCP_CALL_DEADLINE_SECONDS
