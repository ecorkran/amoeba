"""The page's fixtures hold the bodies the hub gives (380 UI Specifications).

The app and the hub cannot drift apart without a test failing: the page's Vitest test
parses the same files with its Zod schemas."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import TypeAdapter

from amoeba.operations.answer import AnswerOutcome, AnswerRecorded
from amoeba.operations.dismiss import DismissOutcome, DismissResult
from amoeba.operations.list_registry import MachinesView
from amoeba.operations.list_sessions import (
    BOARD_STATE_ORDER,
    BoardState,
    SessionsView,
    board_key,
    board_state,
)
from amoeba.operations.needs_you_models import (
    NeedsYouKind,
    NeedsYouResult,
    WaitingWorkKind,
)
from amoeba.operations.session_models import SessionOutcome, SessionResult
from amoeba.wire.protocol import (
    REFUSAL_STATUS,
    DoneReply,
    RefusalCode,
    RefusedReply,
)

PAGE_DIRECTORY = Path(__file__).parent.parent / "page"
FIXTURE_DIRECTORY = PAGE_DIRECTORY / "fixtures"
FIXTURES = sorted(FIXTURE_DIRECTORY.glob("*.json"))
#: The reads' fixture keys and the model each one's done body is read into.
READS: dict[str, type[MachinesView | SessionsView | NeedsYouResult]] = {
    "machines": MachinesView,
    "sessions": SessionsView,
    "needsYou": NeedsYouResult,
}
#: The writes' fixture keys and what each one's done body is read into.
WRITES: dict[str, TypeAdapter[Any]] = {
    "answer": TypeAdapter(AnswerRecorded),
    "dismiss": TypeAdapter(DismissResult),
}


def _fixture(path: Path) -> dict[str, Any]:
    return cast("dict[str, Any]", json.loads(path.read_text(encoding="utf-8")))


def _session_routes(fixture: dict[str, Any]) -> list[dict[str, Any]]:
    """Every ``session`` reply of a set, a dropped connection left out."""
    routes = [*fixture["session"]["byId"].values(), fixture["session"]["other"]]
    return [route for route in routes if not route.get("drop")]


def _write_routes(fixture: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """Every reply of a write of a set, a dropped connection left out."""
    routes = [*fixture[key]["byRun"].values(), fixture[key]["other"]]
    return [route for route in routes if not route.get("drop")]


def test_the_five_sets_are_there() -> None:
    assert [path.stem for path in FIXTURES] == [
        "empty",
        "full",
        "older-hub",
        "signed-out",
        "unreachable",
    ]


@pytest.mark.parametrize("path", FIXTURES, ids=lambda path: path.stem)
def test_every_done_body_validates_into_the_operation_result(path: Path) -> None:
    fixture = _fixture(path)
    for key, model in READS.items():
        route = fixture[key]
        if route.get("drop"):
            continue
        reply = route["body"]
        if reply["outcome"] == "done":
            assert route["status"] == 200
            DoneReply.model_validate(reply)
            model.model_validate(reply["result"])
    for route in _session_routes(fixture):
        if route["body"]["outcome"] == "done":
            assert route["status"] == 200
            DoneReply.model_validate(route["body"])
            SessionResult.model_validate(route["body"]["result"])
    for key, adapter in WRITES.items():
        for route in _write_routes(fixture, key):
            if route["body"]["outcome"] == "done":
                assert route["status"] == 200
                DoneReply.model_validate(route["body"])
                adapter.validate_python(route["body"]["result"])


@pytest.mark.parametrize("path", FIXTURES, ids=lambda path: path.stem)
def test_every_refused_body_is_a_refused_reply_with_a_known_code(path: Path) -> None:
    fixture = _fixture(path)
    routes = [fixture[key] for key in ("signIn", *READS)]
    writes = [route for key in WRITES for route in _write_routes(fixture, key)]
    for route in [*routes, *_session_routes(fixture), *writes]:
        if route.get("drop") or route["body"]["outcome"] != "refused":
            continue
        refused = RefusedReply.model_validate(route["body"])
        assert refused.code in set(RefusalCode)
        assert route["status"] == REFUSAL_STATUS[RefusalCode(refused.code)]


def test_full_is_the_design_sample() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    machines = MachinesView.model_validate(fixture["machines"]["body"]["result"])
    sessions = SessionsView.model_validate(fixture["sessions"]["body"]["result"])
    assert sum(1 for machine in machines.machines if machine.behind) == 1
    assert any(len(row.programs) == 2 for row in sessions.sessions)
    assert any(not row.programs for row in sessions.sessions)
    assert {board_state(row.report) for row in sessions.sessions} == set(BoardState)
    assert list(sessions.sessions) == sorted(sessions.sessions, key=board_key)


def test_full_has_a_page_for_each_card_and_for_an_ended_session() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    rows = SessionsView.model_validate(fixture["sessions"]["body"]["result"]).sessions
    pages = {
        session_id: SessionResult.model_validate(route["body"]["result"])
        for session_id, route in fixture["session"]["byId"].items()
    }
    for row in rows:
        assert pages.pop(row.session_id).session == row
    (ended,) = pages.values()
    assert ended.outcome is SessionOutcome.ENDED


def test_full_has_an_entry_of_every_kind_in_the_hubs_order() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    result = NeedsYouResult.model_validate(fixture["needsYou"]["body"]["result"])
    kinds = [entry.kind for entry in result.entries]
    assert kinds == sorted(kinds, key=list(NeedsYouKind).index)
    assert set(kinds) == set(NeedsYouKind)
    work = [each for machine in result.machines for each in machine.waiting_work]
    assert [each.kind for each in work] == [WaitingWorkKind.ANSWER]
    assert any(machine.runs_reported_at is None for machine in result.machines)


def test_full_answers_each_write_as_the_hub_does() -> None:
    """An answer for a machine that is asleep and for a removed one, a dismissal, and a
    question that no longer waits."""
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    recorded = {
        run_id: WRITES["answer"].validate_python(route["body"]["result"])
        for run_id, route in fixture["answer"]["byRun"].items()
    }
    for run_id, answer in recorded.items():
        assert answer.claim is None
        assert answer.result.outcome is AnswerOutcome.RECORDED
        assert answer.result.key.run_id == run_id
        # The page has no machine of its own, so one of the two is always said.
        assert (answer.result.resume is None) != (
            answer.result.waiting_on_machine is None
        )
    assert {answer.result.resume is None for answer in recorded.values()} == {
        True,
        False,
    }
    for route in fixture["dismiss"]["byRun"].values():
        dismissed = WRITES["dismiss"].validate_python(route["body"]["result"])
        assert dismissed.outcome is DismissOutcome.DISMISSED
    for key in WRITES:
        assert fixture[key]["other"]["body"]["code"] == RefusalCode.NOT_WAITING


def test_the_page_has_the_boards_states_in_the_hubs_order() -> None:
    """``BoardState`` in ``layout.ts``, whose order is the columns' (382 D6)."""
    layout = (PAGE_DIRECTORY / "src" / "board" / "layout.ts").read_text(
        encoding="utf-8"
    )
    states = re.search(r"export const BoardState = \{(.*?)\} as const;", layout, re.S)
    assert states is not None
    assert re.findall(r'"([^"]+)"', states.group(1)) == [
        state.value for state in BOARD_STATE_ORDER
    ]
