"""``give_mandate``: the user tells a session from its page to carry on (slice 325,
D3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from store.mandate_support import TERMS
from store.table_rows import all_rows

from amoeba.operations.mandate_models import MandateView
from amoeba.operations.mandate_parts import STOPS_MAX
from amoeba.operations.page_calls import GIVE_MANDATE, run_page_call
from amoeba.operations.page_mandate_models import (
    GiveMandateOutcome,
    GiveMandateRejection,
    GiveMandateResult,
)
from amoeba.operations.served_types import ServedEdges
from amoeba.operations.steps.models_mandates import NextOutcome
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.case_values import CaseState
from amoeba.store.mandate_values import HoldReason, MandateEnd, MandateState
from amoeba.store.programs import remove_member
from amoeba.store.vocabulary import Door, SaidSource
from amoeba.wire.times import DOOR_VERSION
from operations.case_steps_support import CONVERSATION
from operations.mandate_rig import SESSION, MandateRig
from operations.message_support import RECIPIENT, open_message_store

SENTENCE = (
    "Carry on with initiative 100: each slice end to end, to the last merge. "
    "Stop before 101."
)
NO_HOOK, OTHER_CONVERSATION = "b" * 32, "another-conversation"


class GiveRig(MandateRig):
    door_version = DOOR_VERSION

    def picked(self, **changed: Any) -> dict[str, Any]:
        return {
            "session": SESSION,
            "initiative": 100,
            "order": "slices",
            "stops": [{"slice": 101}],
            "key": str(uuid4()),
            **changed,
        }

    def press(self, document: dict[str, Any]) -> GiveMandateResult:
        edges = ServedEdges(lambda: self.now, lambda: self.config, self.door_version)
        result = run_page_call(GIVE_MANDATE, self.store, document, edges)
        assert isinstance(result, GiveMandateResult)
        return result

    def gives(self, **changed: Any) -> tuple[MandateView, UserMessageView]:
        result = self.press(self.picked(**changed))
        assert result.outcome is GiveMandateOutcome.GIVEN, result
        assert result.mandate is not None and result.message is not None
        return result.mandate, result.message

    def refuses(self, **changed: Any) -> tuple[GiveMandateRejection | None, str]:
        """Why there is none. Nothing is written."""
        before = all_rows(self.store)
        result = self.press(self.picked(**changed))
        assert result.outcome is GiveMandateOutcome.REJECTED
        assert (result.mandate, result.message) == (None, None)
        assert all_rows(self.store) == before
        return result.rejection, " ".join(result.problems)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[GiveRig]:
    for store in open_message_store(tmp_path):
        opened = GiveRig(store)
        opened.beat()
        yield opened


def test_the_record_the_mandate_and_the_message_are_one_sentence(rig: GiveRig) -> None:
    mandate, message = rig.gives()

    assert (mandate.words, message.text) == (SENTENCE, SENTENCE)
    assert (mandate.said, message.said) == ((message.said,), 1)
    assert (mandate.state, mandate.given_via) == (MandateState.STANDING, Door.PAGE)
    assert (mandate.conversation, mandate.session_lives) == (CONVERSATION, True)
    assert mandate.member.id == RECIPIENT
    assert (mandate.steps_left, mandate.step) == (None, None)
    assert (message.session_id, message.mandate) == (SESSION, mandate.mandate)
    rows = all_rows(rig.store)["said_records"]
    assert SaidSource.PAGE.value in str(rows)


def test_what_was_picked_is_what_the_mandate_holds(rig: GiveRig) -> None:
    stops = [{"slice": 101, "phase": "build"}]
    mandate, _ = rig.gives(order="phases", through="tasks", last_slice=102, stops=stops)

    assert mandate.words == (
        "Carry on with initiative 100: all designs, then all task breakdowns, to the "
        "task breakdown of 102. Stop before the build of 101."
    )
    assert mandate.parts.model_dump(mode="json", exclude={"conditions"}) == {
        "initiative": 100,
        "order": "phases",
        "through": "tasks",
        "last_slice": 102,
        "stops": [{"slice": 101, "phase": "build", "passed": False}],
    }


def test_pressed_twice_there_is_one_of_each(rig: GiveRig) -> None:
    document = rig.picked()
    first = rig.press(document)
    before = all_rows(rig.store)
    rig.later(timedelta(seconds=5))

    second = rig.press(document | {"key": document["key"].upper()})

    assert second == first
    assert all_rows(rig.store) == before


def test_its_own_message_is_not_read_as_a_word_about_it(rig: GiveRig) -> None:
    """The first look finds nothing the user wrote since, and gives the first step."""
    rig.gives(stops=[])

    looked = rig.look()
    assert looked is not None and looked.page_words == ()
    assert (rig.step().slice, rig.step().number) == (100, 1)


def test_a_mistyped_slice_is_held_at_the_first_look_and_given_anew(
    rig: GiveRig,
) -> None:
    rig.gives(stops=[{"slice": 999}])

    assert rig.next().outcome is not NextOutcome.STEP
    held = rig.mandate(1)
    assert (held.state, held.hold_reason) == (
        MandateState.HELD,
        HoldReason.NOT_IN_PLAN,
    )
    assert rig.steps() == ()

    again, _ = rig.gives(stops=[])

    assert rig.mandate(1).end_reason is MandateEnd.REPLACED
    assert (again.mandate, rig.step().slice) == (2, 100)
    assert len(rig.steps(2)) == 1


def test_it_is_their_next_word_to_the_session(rig: GiveRig) -> None:
    """What waited on them in the session is answered by it, as by any message."""
    number, _ = rig.open_judged()
    asked = {"question": "Release now?", "recommendation": "Release it."}
    rig.settle(number, verdict="for_pm", text="Theirs.", needs="release", **asked)
    rig.later(timedelta(seconds=1))

    _, message = rig.gives()

    case = rig.case(number)
    assert (case.status.state, case.closed_said) == (CaseState.CLOSED, message.said)


@pytest.mark.parametrize(
    ("changed", "field"),
    [
        ({"initiative": 0}, "initiative"),
        ({"initiative": "100"}, "initiative"),
        ({"order": None}, "order"),
        ({"order": "backwards"}, "order"),
        ({"stops": [{"slice": 101}] * (STOPS_MAX + 1)}, "stops"),
        ({"last_slice": -1}, "last_slice"),
        ({"session": SESSION[:8]}, "session"),
        ({"key": "again"}, "key"),
        ({"conditions": ["when it is late"]}, "conditions"),
    ],
)
def test_a_document_of_another_form_names_the_field(
    rig: GiveRig, changed: dict[str, Any], field: str
) -> None:
    rejection, problem = rig.refuses(**changed)

    assert rejection is GiveMandateRejection.MALFORMED
    assert problem.startswith(field)


def test_a_session_that_is_not_live(rig: GiveRig) -> None:
    unknown, _ = rig.refuses(session="9" * 32)
    rig.later(timedelta(seconds=rig.config.session_stale_seconds + 1))
    gone, problem = rig.refuses()

    assert unknown is gone is GiveMandateRejection.NO_SUCH_SESSION
    assert "it has ended" in problem


def test_a_session_of_a_removed_member(rig: GiveRig) -> None:
    with rig.store.write() as transaction:
        remove_member(transaction, RECIPIENT, rig.now)

    assert rig.refuses()[0] is GiveMandateRejection.NO_SUCH_SESSION


def test_a_session_that_is_behind(rig: GiveRig) -> None:
    rig.door_version = DOOR_VERSION + 1

    assert rig.refuses()[0] is GiveMandateRejection.SESSION_BEHIND


def test_a_session_that_no_hook_reports_for(rig: GiveRig) -> None:
    rig.beat(NO_HOOK, conversation=None)

    rejection, problem = rig.refuses(session=NO_HOOK)

    assert rejection is GiveMandateRejection.NO_CONVERSATION
    assert "amoeba init" in problem


def test_a_project_with_no_checkout_on_the_sessions_machine(rig: GiveRig) -> None:
    with rig.store.write() as transaction:
        transaction.execute("DELETE FROM checkouts")

    rejection, problem = rig.refuses()

    assert rejection is GiveMandateRejection.NO_CHECKOUT
    assert "amoeba add" in problem


def test_a_session_that_carries_another_initiative(rig: GiveRig) -> None:
    rig.gives()

    rejection, problem = rig.refuses(initiative=200)

    assert rejection is GiveMandateRejection.SESSION_BUSY
    assert "initiative 100" in problem and "mandate 1" in problem


def test_another_session_takes_the_initiative_over(rig: GiveRig) -> None:
    rig.gives()
    rig.beat(NO_HOOK, conversation=OTHER_CONVERSATION)

    second, _ = rig.gives(session=NO_HOOK)

    assert second.conversation == OTHER_CONVERSATION
    assert rig.mandate(1).end_reason is MandateEnd.REPLACED


def test_a_key_that_sent_another_message_gives_none(rig: GiveRig) -> None:
    key = str(uuid4())
    edges = ServedEdges(lambda: rig.now, lambda: rig.config, DOOR_VERSION)
    document = {"session": SESSION, "text": "Friday", "key": key}
    run_page_call("write_to_session", rig.store, document, edges)

    rejection, problem = rig.refuses(key=key)

    assert rejection is GiveMandateRejection.MALFORMED
    assert problem.startswith("key")
    assert rig.count_mandates() == 0


def test_the_terms_of_the_tests_are_not_the_ones_given(rig: GiveRig) -> None:
    """``directory`` and ``machine`` are the session's own, from the hub's rows."""
    mandate, _ = rig.gives()

    assert (mandate.machine, mandate.directory) != (TERMS.machine, TERMS.directory)
    assert mandate.machine == "local"
