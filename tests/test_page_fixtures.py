"""The page's fixtures hold the bodies the hub gives (380 UI Specifications).

The app and the hub cannot drift apart without a test failing: the page's Vitest test
parses the same files with its Zod schemas."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, cast

import pytest

from amoeba.operations.list_registry import MachinesView
from amoeba.operations.list_sessions import (
    BOARD_STATE_ORDER,
    BoardState,
    SessionsView,
    board_key,
    board_state,
)
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply

PAGE_DIRECTORY = Path(__file__).parent.parent / "page"
FIXTURE_DIRECTORY = PAGE_DIRECTORY / "fixtures"
FIXTURES = sorted(FIXTURE_DIRECTORY.glob("*.json"))
#: The reads' fixture keys and the model each one's done body is read into.
READS: dict[str, type[MachinesView] | type[SessionsView]] = {
    "machines": MachinesView,
    "sessions": SessionsView,
}


def _fixture(path: Path) -> dict[str, Any]:
    return cast("dict[str, Any]", json.loads(path.read_text(encoding="utf-8")))


def test_the_four_sets_are_there() -> None:
    assert [path.stem for path in FIXTURES] == [
        "empty",
        "full",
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


@pytest.mark.parametrize("path", FIXTURES, ids=lambda path: path.stem)
def test_every_refused_body_is_a_refused_reply_with_a_known_code(path: Path) -> None:
    fixture = _fixture(path)
    for key in ("signIn", *READS):
        route = fixture[key]
        if route.get("drop") or route["body"]["outcome"] != "refused":
            continue
        refused = RefusedReply.model_validate(route["body"])
        assert refused.code in set(RefusalCode)
        assert route["status"] >= 400


def test_full_is_the_design_sample() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    machines = MachinesView.model_validate(fixture["machines"]["body"]["result"])
    sessions = SessionsView.model_validate(fixture["sessions"]["body"]["result"])
    assert sum(1 for machine in machines.machines if machine.behind) == 1
    assert any(len(row.programs) == 2 for row in sessions.sessions)
    assert any(not row.programs for row in sessions.sessions)
    assert {board_state(row.report) for row in sessions.sessions} == set(BoardState)
    assert list(sessions.sessions) == sorted(sessions.sessions, key=board_key)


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
