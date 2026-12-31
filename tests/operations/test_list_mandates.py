"""``list mandates`` (slice 325, UI Specifications, D9)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.list_view import list_view
from amoeba.operations.mandate_models import MandatesView
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.status_models import StatusResult
from amoeba.store.mandate_ends import end
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepState,
)
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from amoeba.wire.times import DOOR_VERSION
from operations.case_steps_support import CONFIG, open_document
from operations.mandate_looks import PLAN
from operations.mandate_rig import HE_SAID, MandateRig
from operations.message_support import open_message_store


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _answer(rig: MandateRig, **asked: object) -> object:
    return list_view(
        rig.store,
        rig.config,
        {"subject": "mandates", **asked},
        here=None,
        clock=lambda: rig.now,
        door_version=DOOR_VERSION,
    )


def _list(rig: MandateRig, **asked: object) -> MandatesView:
    view = _answer(rig, **asked)
    assert isinstance(view, MandatesView)
    return view


def _another(rig: MandateRig) -> int:
    """A mandate that another session carries."""
    said = rig.say("entry-other", "carry on with 120", conversation="other")
    given = rig.given(said, parts={"initiative": 120})
    return given.mandate


def test_none_is_an_empty_list(rig: MandateRig) -> None:
    assert _list(rig) == MandatesView(decides=True, notice=None, mandates=())


def test_the_singular_names_it_too(rig: MandateRig) -> None:
    rig.given()

    assert _answer(rig, subject="mandate") == _list(rig)


def test_a_standing_one_shows_its_words_its_step_and_what_is_left(
    rig: MandateRig,
) -> None:
    rig.given()
    step = rig.step()

    (shown,) = _list(rig).mandates

    assert (shown.state, shown.words, shown.session_lives) == (
        MandateState.STANDING,
        HE_SAID,
        True,
    )
    assert shown.step is not None
    assert (shown.step.run_id, shown.step.state) == (step.run_id, StepState.CLAIMED)
    assert shown.steps_left == rig.mandate().steps_left


def test_a_held_one_has_its_question_under_the_notice(rig: MandateRig) -> None:
    rig.given(parts={"stops": [{"slice": PLAN.slices[0].number}]})
    rig.next()

    view = _list(rig)

    assert view.notice == QUOTED_DATA_NOTICE
    (shown,) = view.mandates
    assert shown.hold is not None
    assert shown.hold.reason is HoldReason.STOP
    assert shown.hold.question == rig.case(shown.hold.case).question


def test_the_ended_ones_come_with_all_the_newest_first(rig: MandateRig) -> None:
    for _ in range(2):
        rig.given()
        mandate = rig.mandate(rig.count_mandates())
        with rig.store.write() as transaction:
            end(transaction, mandate, MandateEnd.WITHDRAWN, rig.now, door=Door.CLI)
    goes_on = _another(rig)

    assert [each.mandate for each in _list(rig).mandates] == [goes_on]
    assert [each.mandate for each in _list(rig, all=True).mandates] == [goes_on, 2, 1]


def test_a_session_that_is_gone_says_so_before_the_sweep(rig: MandateRig) -> None:
    rig.given()
    rig.now += timedelta(seconds=CONFIG.session_stale_seconds + 1)

    (shown,) = _list(rig).mandates

    assert (shown.state, shown.session_lives) == (MandateState.STANDING, False)
    assert rig.mandate().lost_at is None


@pytest.mark.parametrize("held", [False, True])
def test_one_whose_time_is_over_has_ended_before_the_sweep(
    rig: MandateRig, held: bool
) -> None:
    stops = [{"slice": 101}] if held else []
    rig.given(parts={"stops": stops})
    if held:
        rig.next()
    else:
        rig.step()
    closes_at = rig.mandate().closes_at
    rig.now = closes_at

    assert _list(rig).mandates == ()
    (shown,) = _list(rig, all=True).mandates
    assert (shown.state, shown.end_reason, shown.state_changed_at) == (
        MandateState.ENDED,
        MandateEnd.AGED,
        closes_at,
    )
    assert (shown.hold, shown.session_lives) == (None, None)
    assert rig.mandate().state is not MandateState.ENDED
    # The sweep writes what was shown.
    rig.run("case_open", open_document(conversation="other"))
    assert _list(rig, all=True).mandates == (shown,)


def test_decisions_off_are_said(rig: MandateRig) -> None:
    rig.given()
    rig.configure(stand_in_decides=False)

    view = _list(rig)

    assert not view.decides
    assert len(view.mandates) == 1


def test_a_program_does_not_narrow_it(rig: MandateRig) -> None:
    refused = _answer(rig, program="demo")

    assert isinstance(refused, StatusResult)
    assert refused.rejection is RejectCode.MALFORMED
