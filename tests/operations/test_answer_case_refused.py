"""An answer to a case that is refused, and what is just taken (slice 324, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.answer import AnswerOutcome, AnswerRejection
from amoeba.operations.case_recommendation import CASE_ANSWER_MAX_CHARS
from amoeba.operations.errors import NOT_WAITING, CallRefused
from amoeba.store.case_values import (
    CaseClosedReason,
    CaseReason,
    CaseState,
)
from amoeba.store.row_values import encode_timestamp
from amoeba.store.vocabulary import (
    Door,
)
from operations.answer_case_rig import (
    TEXT,
    answer,
    answered,
    asks_to_decide,
    case_of,
    count,
)
from operations.needs_you_rig import CASE_WAITS, asks
from operations.work_support import CONFIG, Rig, open_rig

MACHINE_DOORS = pytest.mark.parametrize("door", [Door.CLI, Door.MCP])
EVERY_DOOR = pytest.mark.parametrize("door", list(Door))
STALE = timedelta(seconds=CONFIG.session_stale_seconds)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


@EVERY_DOOR
def test_an_answer_may_have_4000_characters_and_no_more(rig: Rig, door: Door) -> None:
    number = asks_to_decide(rig)

    refused = answer(rig, door, case=number, text="x" * (CASE_ANSWER_MAX_CHARS + 1))
    assert (refused.outcome, refused.rejection) == (
        AnswerOutcome.REJECTED,
        AnswerRejection.MALFORMED,
    )
    assert "4000" in refused.problems[0]
    assert case_of(rig, number).status.state is CaseState.FOR_PM

    longest = "x" * CASE_ANSWER_MAX_CHARS
    assert answered(rig, door, case=number, text=longest).words == longest


@pytest.mark.parametrize(
    ("recommendation", "says"),
    [(None, "recommends nothing"), ("x" * CASE_ANSWER_MAX_CHARS, "too long")],
)
@EVERY_DOOR
def test_recommended_needs_a_recommendation_that_an_answer_can_hold(
    rig: Rig, door: Door, recommendation: str | None, says: str
) -> None:
    number = asks_to_decide(rig, recommendation)

    refused = answer(rig, door, case=number, text=None, recommended=True)

    assert refused.rejection is AnswerRejection.NO_RECOMMENDATION
    assert says in refused.problems[0]
    assert case_of(rig, number).status.state is CaseState.FOR_PM
    assert count(rig.store, "said_records") == 0


_MARKED = "MARKED-TEXT"
_STATES: list[tuple[CaseState, dict[str, str], str]] = [
    (CaseState.JUDGING, {}, "still judging"),
    (CaseState.SETTLED, {"decision": _MARKED}, "settled"),
    (CaseState.CLOSED, {"closed_reason": "aged"}, "waited too long"),
    (
        CaseState.CLOSED,
        {"closed_reason": "dismissed", "closed_via": "cli"},
        "dismissed",
    ),
]


@pytest.mark.parametrize(("state", "columns", "says"), _STATES)
@MACHINE_DOORS
def test_a_case_that_is_not_his_is_not_open_and_says_what_became_of_it(
    rig: Rig, door: Door, state: CaseState, columns: dict[str, str], says: str
) -> None:
    later = encode_timestamp(rig.now + CASE_WAITS)
    number = asks(rig, state=state, judge_by=later, asked=_MARKED, **columns)

    refused = answer(rig, door, case=number)

    assert refused.rejection is AnswerRejection.NOT_OPEN
    (problem,) = refused.problems
    assert says in problem and f"amoeba activity case:{number}" in problem
    assert _MARKED not in problem
    with pytest.raises(CallRefused) as on_page:
        answer(rig, case=number)
    assert on_page.value.code == NOT_WAITING


def test_a_case_that_is_not_there(rig: Rig) -> None:
    assert answer(rig, Door.CLI, case=7).rejection is AnswerRejection.NO_SUCH_CASE
    with pytest.raises(CallRefused) as on_page:
        answer(rig, case=7)
    assert on_page.value.code == NOT_WAITING


@EVERY_DOOR
def test_a_judgement_that_never_came_back_can_be_answered(rig: Rig, door: Door) -> None:
    number = asks(rig, state=CaseState.JUDGING)

    answered(rig, door, case=number)

    status = case_of(rig, number).status
    assert (status.reason, status.closed_reason) == (
        CaseReason.NO_REPLY,
        CaseClosedReason.ANSWERED,
    )


@MACHINE_DOORS
def test_a_case_that_aged_with_no_sweep_cannot(rig: Rig, door: Door) -> None:
    number = asks_to_decide(rig)
    rig.advance(CASE_WAITS)

    refused = answer(rig, door, case=number)

    assert refused.rejection is AnswerRejection.NOT_OPEN
    assert "waited too long" in refused.problems[0]
    with pytest.raises(CallRefused):
        answer(rig, case=number)


@pytest.mark.parametrize(
    "document",
    [
        {"case": 1, "run_id": "run-1", "text": TEXT},
        {"text": TEXT},
        {"case": 1, "text": TEXT, "recommended": True},
        {"case": 1},
        {"case": 1, "text": TEXT, "paused_at": "2026-11-10T09:00:00+00:00"},
        {"run_id": "run-1", "recommended": True},
        {"run_id": "run-1"},
        {"case": 0, "text": TEXT},
        {"case": "1", "text": TEXT},
        {"case": 2**63, "text": TEXT},
        {"case": 1, "text": "  "},
    ],
)
def test_a_request_names_one_question_and_gives_one_answer(
    rig: Rig, document: dict[str, object]
) -> None:
    number = asks_to_decide(rig)
    assert number == 1

    refused = answer(rig, Door.CLI, **{"text": None, **document})

    assert refused.rejection is AnswerRejection.MALFORMED
    assert refused.problems
    assert case_of(rig, number).status.state is CaseState.FOR_PM
