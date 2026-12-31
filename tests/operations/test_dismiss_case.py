"""``dismiss`` for a case (slice 324, D2, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.answer_case import ClosedCase
from amoeba.operations.dismiss import DismissOutcome, DismissRejection
from amoeba.operations.errors import NOT_WAITING, CallRefused
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.row_values import encode_timestamp
from amoeba.store.vocabulary import Door, SessionState
from operations.answer_case_rig import (
    answered,
    case_of,
    count,
    dismissed,
    session_reports,
)
from operations.needs_you_rig import CASE_WAITS, asks, entries_in
from operations.work_support import Rig, open_rig

REASON = "It no longer matters."
MINUTE = timedelta(minutes=1)
MACHINE_DOORS = pytest.mark.parametrize("door", [Door.CLI, Door.MCP])


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


@pytest.mark.parametrize("door", list(Door))
@pytest.mark.parametrize("reason", [REASON, None])
def test_a_dismissal_closes_the_case_and_tells_nobody(
    rig: Rig, door: Door, reason: str | None
) -> None:
    number = asks(rig)
    session_reports(rig)
    given = {} if reason is None else {"reason": reason}

    result = dismissed(rig, door, case=number, **given)

    assert (result.outcome, result.key) == (DismissOutcome.DISMISSED, None)
    assert result.case == ClosedCase(number, CaseClosedReason.DISMISSED, reason)
    case = case_of(rig, number)
    assert (case.closed_via, case.closed_words) == (door, reason)
    assert case.closed_said is None
    for table in ("messages", "deliveries", "said_records"):
        assert count(rig.store, table) == 0


@MACHINE_DOORS
def test_a_dismissal_from_elsewhere_leaves_the_waiting_session_listed(
    rig: Rig, door: Door
) -> None:
    number = asks(rig)
    session_reports(rig)

    dismissed(rig, door, case=number)

    (window,) = entries_in(rig)
    assert window.kind is NeedsYouKind.SESSION


def test_a_dismissal_on_the_page_hides_the_session_until_it_waits_again(
    rig: Rig,
) -> None:
    number = asks(rig)
    session_reports(rig)

    dismissed(rig, case=number)
    assert entries_in(rig) == ()

    rig.advance(MINUTE)
    session_reports(rig, SessionState.WORKING)
    session_reports(rig)
    (window,) = entries_in(rig)
    assert window.kind is NeedsYouKind.SESSION


@MACHINE_DOORS
def test_a_case_that_is_closed_already_is_unchanged_and_says_how(
    rig: Rig, door: Door
) -> None:
    number = asks(rig)
    answered(rig, Door.CLI, case=number)

    result = dismissed(rig, door, case=number, reason=REASON)

    assert result.outcome is DismissOutcome.UNCHANGED
    assert result.case is not None
    assert result.case.closed is CaseClosedReason.ANSWERED
    assert case_of(rig, number).closed_words != REASON
    with pytest.raises(CallRefused) as on_page:
        dismissed(rig, case=number)
    assert on_page.value.code == NOT_WAITING


@MACHINE_DOORS
def test_a_case_that_aged_with_no_sweep_is_unchanged(rig: Rig, door: Door) -> None:
    number = asks(rig)
    rig.advance(CASE_WAITS)

    result = dismissed(rig, door, case=number)

    assert result.outcome is DismissOutcome.UNCHANGED
    assert result.case == ClosedCase(number, CaseClosedReason.AGED, None)
    with pytest.raises(CallRefused):
        dismissed(rig, case=number)


@pytest.mark.parametrize("state", [CaseState.JUDGING, CaseState.SETTLED])
@MACHINE_DOORS
def test_a_case_that_is_judged_or_settled_is_not_open(
    rig: Rig, door: Door, state: CaseState
) -> None:
    later = encode_timestamp(rig.now + CASE_WAITS)
    number = asks(rig, state=state, judge_by=later)

    result = dismissed(rig, door, case=number)

    assert result.rejection is DismissRejection.NOT_OPEN
    assert case_of(rig, number).status.state is state
    with pytest.raises(CallRefused) as on_page:
        dismissed(rig, case=number)
    assert on_page.value.code == NOT_WAITING


def test_a_judgement_that_never_came_back_can_be_dismissed(rig: Rig) -> None:
    number = asks(rig, state=CaseState.JUDGING)

    assert dismissed(rig, case=number).outcome is DismissOutcome.DISMISSED
    assert case_of(rig, number).status.reason is CaseReason.NO_REPLY


@MACHINE_DOORS
def test_a_case_that_is_not_there(rig: Rig, door: Door) -> None:
    result = dismissed(rig, door, case=7)

    assert result.rejection is DismissRejection.NO_SUCH_CASE


@pytest.mark.parametrize(
    "document",
    [
        {"case": 1, "run_id": "run-1", "reason": REASON},
        {"case": 1, "paused_at": "2026-11-10T09:00:00+00:00"},
        {"reason": REASON},
        {"run_id": "run-1"},
        {"case": 1, "reason": " "},
    ],
)
def test_a_request_names_one_question_and_a_run_needs_a_reason(
    rig: Rig, document: dict[str, object]
) -> None:
    number = asks(rig)

    result = dismissed(rig, Door.CLI, **document)

    assert result.rejection is DismissRejection.MALFORMED
    assert case_of(rig, number).status.state is CaseState.FOR_PM
