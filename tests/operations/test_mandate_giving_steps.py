"""``mandate_terms`` and ``mandate_give`` (slice 325, D1, D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from hub.call_support import machine_with_token
from store.message_support import NOW
from store.seed import insert_checkout

from amoeba.operations.mandate_models import CarryOnRejection
from amoeba.operations.mandate_parts import (
    CONDITION_MAX_CHARS,
    CONDITIONS_MAX,
    STOPS_MAX,
    MandateParts,
    StopPart,
)
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.store.case_ends import close_answered
from amoeba.store.case_values import CaseReason
from amoeba.store.machines import ActingMachine, act_as_local, machine_id_by_name
from amoeba.store.mandate_ends import end
from amoeba.store.mandate_values import (
    MandateEnd,
    MandateState,
    StepPhase,
    WorkOrder,
)
from amoeba.store.said import record_page_words
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.case_steps_support import CONFIG, CONVERSATION, OPEN_DAYS
from operations.mandate_rig import HE_SAID, MandateRig, give_document
from operations.message_support import (
    CHECKOUT_PATH,
    RECIPIENT,
    RECIPIENT_NAME,
    SENDER,
    STRANGER,
    open_message_store,
)

MARKER = "XQZMARKERXQZ"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _end(rig: MandateRig, number: int, reason: MandateEnd, door: Door | None) -> None:
    mandate = rig.mandate(number)
    with rig.store.write() as transaction:
        end(transaction, mandate, reason, rig.now, door=door)


# --- what is given -----------------------------------------------------------------


def test_the_terms_are_the_records_the_carrier_and_the_checks_limits(
    rig: MandateRig,
) -> None:
    first = rig.say("entry-1", "carry on with 100")
    second = rig.say("entry-2", "end to end", question="In which order?")

    reply = rig.terms(second, first)

    assert (reply.refused, reply.given) == (None, None)
    assert reply.terms is not None
    assert [record.id for record in reply.terms.records] == [first, second]
    assert reply.terms.records[1].question == "In which order?"
    assert reply.terms.conversation == CONVERSATION
    assert reply.terms.limits.model == CONFIG.judge_check_model
    assert reply.terms.limits.seconds == CONFIG.judge_turn_seconds
    assert reply.terms.limits.max_cost_usd == CONFIG.judge_max_cost_usd
    assert rig.count_mandates() == 0


def test_a_mandate_is_written_with_the_users_words_and_where_it_is_carried(
    rig: MandateRig,
) -> None:
    first = rig.say("entry-1", "carry on with 100")
    second = rig.say("entry-2", "end to end, stop before 102")

    view = rig.given(
        first,
        second,
        parts={"stops": [{"slice": 102}], "conditions": ["not if it is long"]},
    )

    assert view.parts == MandateParts(
        initiative=100,
        order=WorkOrder.SLICES,
        stops=(StopPart(slice=102, phase=StepPhase.DESIGN),),
        conditions=("not if it is long",),
    )
    assert (view.member.id, view.member.name) == (RECIPIENT, RECIPIENT_NAME)
    assert (view.machine, view.directory) == ("local", str(CHECKOUT_PATH))
    assert view.conversation == CONVERSATION
    assert view.said == (first, second)
    assert view.words == "carry on with 100\nend to end, stop before 102"
    assert (view.given_via, view.given_at) == (Door.MCP, NOW)
    assert (view.state, view.hold, view.step) == (MandateState.STANDING, None, None)
    assert (view.steps_left, view.session_lives) == (6, True)
    assert view.closes_at == NOW + OPEN_DAYS


def test_it_begins_after_the_newest_record_it_was_given_with(rig: MandateRig) -> None:
    rig.say("entry-0", "hello")
    number = rig.say("entry-1", HE_SAID)
    rig.say("entry-2", "wait, not yet")

    rig.given(number)

    assert rig.mandate().read.entry == "entry-1"
    assert rig.mandate().read.page_said == number


def test_the_first_session_is_the_carrier_whoever_calls(rig: MandateRig) -> None:
    """The number is what names the session: the call holds none."""
    number = rig.say("entry-1", HE_SAID, conversation="the-first")

    assert rig.given(number).conversation == "the-first"


def test_a_message_from_the_page_counts_for_the_session_it_was_sent_to(
    rig: MandateRig,
) -> None:
    rig.say("entry-1", "hello")
    number = rig.write_on_page(HE_SAID)

    view = rig.given(number)

    assert (view.conversation, view.said) == (CONVERSATION, (number,))
    assert rig.mandate().read.entry == "entry-1"


def test_an_answer_on_the_page_to_a_case_counts(rig: MandateRig) -> None:
    case = rig.open(unjudged=CaseReason.TURN_LIMIT.value).case
    with rig.store.write() as transaction:
        number = record_page_words(
            transaction, HE_SAID, "Go on?", "key", now=NOW, expires_at=NOW + OPEN_DAYS
        )
        assert close_answered(
            transaction,
            case,
            HE_SAID,
            said=number,
            door=Door.PAGE,
            took=False,
            now=NOW,
        )

    assert rig.given(number).conversation == CONVERSATION


# --- where it is carried -----------------------------------------------------------


def _machine(rig: MandateRig, name: str, path: str | None) -> ActingMachine:
    """Another machine, with a checkout of the member when a path is given."""
    with rig.store.write() as transaction:
        machine_with_token(transaction, name, f"hash-of-{name}", NOW)
        number = machine_id_by_name(transaction, name)
        row = transaction.execute("SELECT owner_id FROM owners").fetchone()
    assert number is not None
    acting = ActingMachine(number, int(row[0]))
    if path is not None:
        rig.store.act_as(acting)
        with rig.store.write() as transaction:
            insert_checkout(
                transaction,
                member_id=RECIPIENT,
                cf_project_id=RECIPIENT,
                path=path,
                now=NOW,
            )
        act_as_local(rig.store)
    return acting


def test_the_checkout_is_the_one_on_the_machine_of_the_session(
    rig: MandateRig,
) -> None:
    rig.store.act_as(_machine(rig, "beta", "/beta/checkout"))
    number = rig.say("entry-1", HE_SAID, conversation="on-beta")
    act_as_local(rig.store)

    view = rig.given(number)

    assert (view.machine, view.directory) == ("beta", "/beta/checkout")
    assert view.session_lives is False


def test_a_session_on_a_machine_with_no_checkout_cannot_carry_it(
    rig: MandateRig,
) -> None:
    rig.store.act_as(_machine(rig, "beta", None))
    number = rig.say("entry-1", HE_SAID, conversation="on-beta")
    act_as_local(rig.store)

    assert rig.refusals(number) is CarryOnRejection.NOT_A_MEMBER


# --- the same again, and another ---------------------------------------------------


def test_the_same_call_again_finds_the_mandate(rig: MandateRig) -> None:
    first, second = rig.say("entry-1", HE_SAID), rig.say("entry-2", "end to end")
    parts = {"stops": [{"slice": 102}, {"slice": 101, "phase": "build"}]}
    given = rig.given(first, second, parts=parts)

    again = rig.give(second, first, parts={"stops": parts["stops"][::-1]})

    assert (again.unchanged, again.mandate) == (True, given)
    assert rig.terms(first, second, parts=parts).given == given
    assert rig.count_mandates() == 1


@pytest.mark.parametrize(
    "parts",
    [
        {"order": "phases"},
        {"through": "tasks"},
        {"last_slice": 101},
        {"stops": [{"slice": 101}]},
        {"conditions": ["not if it is long"]},
        {"initiative": 200},
    ],
)
def test_other_parts_from_the_same_words_are_refused(
    rig: MandateRig, parts: dict[str, Any]
) -> None:
    number = rig.say("entry-1", HE_SAID)
    rig.given(number)

    assert rig.refusals(number, parts=parts) is CarryOnRejection.RECORD_USED


def test_newer_words_change_the_mandate_beside_the_ones_that_gave_it(
    rig: MandateRig,
) -> None:
    order = rig.say("entry-1", HE_SAID)
    rig.given(order)
    change = rig.say("entry-2", "and stop before 101")
    parts = {"stops": [{"slice": 101}]}

    changed = rig.given(order, change, parts=parts)

    assert (changed.mandate, changed.said) == (2, (order, change))
    first = rig.mandate(1)
    assert (first.state, first.end_reason) == (MandateState.ENDED, MandateEnd.REPLACED)
    assert rig.give(order, change, parts=parts).unchanged

    another = rig.say("entry-3", "and before 102 too")
    assert rig.given(order, change, another).mandate == 3


@pytest.mark.parametrize(
    ("reason", "door"),
    [(MandateEnd.WITHDRAWN, Door.CLI), (MandateEnd.FINISHED, None)],
)
def test_words_whose_mandate_has_ended_give_none(
    rig: MandateRig, reason: MandateEnd, door: Door | None
) -> None:
    order = rig.say("entry-1", HE_SAID)
    rig.given(order)
    _end(rig, 1, reason, door)
    later = rig.say("entry-2", "thanks")

    assert rig.refusals(order) is CarryOnRejection.RECORD_USED
    assert rig.refusals(order, later) is CarryOnRejection.RECORD_USED


def test_another_order_for_the_initiative_replaces_the_first(rig: MandateRig) -> None:
    """In another session too: an initiative of a member has one mandate."""
    rig.given()
    run = rig.step().run_id
    number = rig.say("entry-2", HE_SAID, conversation="another")

    second = rig.given(number)

    assert (second.mandate, second.conversation) == (2, "another")
    assert rig.mandate(1).end_reason is MandateEnd.REPLACED
    assert [step.run_id for step in rig.steps(1)] == [run]
    assert rig.look() is None


def test_a_session_that_carries_another_initiative_is_busy(rig: MandateRig) -> None:
    rig.given()
    number = rig.say("entry-2", "carry on with 200")

    assert (
        rig.refusals(number, parts={"initiative": 200}) is CarryOnRejection.SESSION_BUSY
    )
    refused = rig.terms(number, parts={"initiative": 200}).refused
    assert refused is not None
    assert "initiative 100" in refused.problem
    assert "mandate 1" in refused.problem

    # Its time is over, so it makes nobody busy.
    rig.later(OPEN_DAYS)
    number = rig.say("entry-3", "carry on with 200")
    rig.given(number, parts={"initiative": 200})


# --- what is refused ---------------------------------------------------------------


def test_a_directory_of_no_member_is_refused(rig: MandateRig) -> None:
    number = rig.say("entry-1", HE_SAID)

    for here in ({"not_a_project": "no project here"}, {"project_id": STRANGER}):
        assert rig.refusals(number, here=here) is CarryOnRejection.NOT_A_MEMBER


def test_a_record_that_is_not_there_yet_or_no_more_is_refused(
    rig: MandateRig,
) -> None:
    number = rig.say("entry-1", HE_SAID)

    assert rig.refusals(number + 1) is CarryOnRejection.NO_SUCH_RECORD
    refused = rig.terms(number, number + 1).refused
    assert refused is not None
    assert "try again" in refused.problem

    rig.later(timedelta(days=CONFIG.said_keep_days))
    assert rig.refusals(number) is CarryOnRejection.NO_SUCH_RECORD


def test_words_on_the_page_to_no_known_conversation_give_none(
    rig: MandateRig,
) -> None:
    rig.beat("b" * 32, conversation=None)
    unknown = rig.write_on_page(HE_SAID, "b" * 32)
    with rig.store.write() as transaction:
        nobody = record_page_words(
            transaction, HE_SAID, None, "key", now=NOW, expires_at=NOW + OPEN_DAYS
        )

    for number in (unknown, nobody):
        assert rig.refusals(number) is CarryOnRejection.NO_SUCH_RECORD


def test_words_of_two_sessions_are_no_one_order(rig: MandateRig) -> None:
    here = rig.say("entry-1", HE_SAID)
    there = rig.say("entry-2", "end to end", conversation="another")

    assert rig.refusals(here, there) is CarryOnRejection.MALFORMED


@pytest.mark.parametrize(
    "changed",
    [
        {"said": []},
        {"said": [1, 2, 3, 4]},
        {"parts": {"initiative": 0, "order": "slices"}},
        {"parts": {"initiative": 100, "order": None}},
        {
            "parts": {
                "initiative": 100,
                "order": "slices",
                "stops": [{"slice": 101}] * (STOPS_MAX + 1),
            }
        },
        {
            "parts": {
                "initiative": 100,
                "order": "slices",
                "conditions": [MARKER] * (CONDITIONS_MAX + 1),
            }
        },
        {
            "parts": {
                "initiative": 100,
                "order": "slices",
                "conditions": [MARKER * CONDITION_MAX_CHARS],
            }
        },
    ],
)
def test_a_document_past_a_limit_is_refused_without_his_words(
    rig: MandateRig, changed: dict[str, Any]
) -> None:
    with pytest.raises(StepDocumentError) as raised:
        rig.run("mandate_terms", give_document(1) | changed)

    assert MARKER not in str(raised.value)


def test_the_member_is_the_callers_and_not_the_sessions(rig: MandateRig) -> None:
    """The user can tell a session of one repo to carry on in another."""
    number = rig.say("entry-1", HE_SAID)

    view = rig.given(number, here={"project_id": SENDER})

    assert (view.member.id, view.conversation) == (SENDER, CONVERSATION)
