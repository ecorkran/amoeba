"""``report_state``: each row of its results (slice 381, D7)."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Mapping
from pathlib import Path
from typing import Any

import anyio
import mcp_types as types
import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT, fake_cf_run
from store_open import open_local_store

from amoeba.mcp.presence import PresenceDeps, PresenceState, ToolPresence
from amoeba.mcp.server import call_tool
from amoeba.mcp.session_tools import (
    NO_LIVE_ROW_REASON,
    NO_TICK_YET_REASON,
    REPORT_STATE,
)
from amoeba.store.models import SessionReport
from amoeba.store.session_reports import newest_reports
from amoeba.store.vocabulary import ReportSource
from amoeba.wiring_presence import HubUnreachableError
from mcp_server.presence_rig import RecordingOutbound, eventually, seed_member
from mcp_server.tick_rig import replied, run_tick, setup

#: A report's line that must reach no log.
MARKER = "MARKER-LINE-3c"
WORKING = {"state": "working", "line": f"Reading the plan {MARKER}"}
SHORT_WAIT = 0.05


@pytest.fixture
def store_path(tmp_path: Path) -> Path:
    path = tmp_path / "amoeba.sqlite3"
    seed_member(path)
    return path


def _presence(
    state: PresenceState, deps: PresenceDeps, wait: float = 5.0
) -> ToolPresence:
    return ToolPresence(state, deps.clock, deps.open_steps, wait)


def _text(result: types.CallToolResult) -> str:
    (block,) = result.content
    assert isinstance(block, types.TextContent)
    return block.text


def _reported(path: Path, state: PresenceState) -> SessionReport | None:
    with open_local_store(path) as store, store.read() as transaction:
        return newest_reports(transaction, (state.session_id,)).get(state.session_id)


def _tick_then_call(
    state: PresenceState,
    deps: PresenceDeps,
    arguments: Mapping[str, object] | None,
    before_call: Callable[[], None] = lambda: None,
) -> types.CallToolResult:
    """The call, made once the first tick has ended."""
    results: list[types.CallToolResult] = []

    async def main() -> None:
        async def scenario() -> None:
            await state.resolved.wait()
            before_call()
            results.append(
                await call_tool(REPORT_STATE, arguments, _presence(state, deps))
            )

        await run_tick(deps, state, RecordingOutbound(), scenario)

    anyio.run(main)
    return results[0]


def test_a_report_is_recorded_for_the_servers_own_session(
    store_path: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    state, deps, opener = setup(store_path, tmp_path)

    result = _tick_then_call(state, deps, WORKING)

    assert result.structured_content == {"outcome": "recorded"}
    assert result.is_error is False
    found = _reported(store_path, state)
    assert found is not None
    assert (found.state.value, found.line) == ("working", WORKING["line"])
    assert found.source is ReportSource.AGENT
    # Given to the step source: the session's own calls are one attempt.
    assert None not in opener.identities
    assert MARKER not in caplog.text


def test_a_call_before_the_first_tick_waits_for_it(
    store_path: Path, tmp_path: Path
) -> None:
    state, deps, _ = setup(store_path, tmp_path)
    results: list[types.CallToolResult] = []

    async def main() -> None:
        async def early_call() -> None:
            results.append(
                await call_tool(REPORT_STATE, WORKING, _presence(state, deps))
            )

        async with anyio.create_task_group() as group:
            group.start_soon(early_call)
            await anyio.sleep(SHORT_WAIT)
            assert results == []

            async def scenario() -> None:
                await eventually(lambda: bool(results), "the call returned")

            await run_tick(deps, state, RecordingOutbound(), scenario)

    anyio.run(main)

    assert results[0].structured_content == {"outcome": "recorded"}


def test_no_tick_within_the_wait_is_no_session_with_a_reason(
    store_path: Path, tmp_path: Path
) -> None:
    state, deps, opener = setup(store_path, tmp_path)

    async def main() -> types.CallToolResult:
        presence = _presence(state, deps, SHORT_WAIT)
        return await call_tool(REPORT_STATE, WORKING, presence)

    result = anyio.run(main)

    assert result.structured_content == {
        "outcome": "no_session",
        "reason": NO_TICK_YET_REASON,
    }
    assert result.is_error is False
    assert opener.opens == 0


def test_a_repo_that_is_no_member_gives_the_presences_reason(
    store_path: Path, tmp_path: Path
) -> None:
    state, deps, _ = setup(
        store_path, tmp_path, cf_run=fake_cf_run(OUTSIDE_ANY_PROJECT)
    )

    result = _tick_then_call(state, deps, WORKING)

    assert state.off_reason is not None
    assert result.structured_content == {
        "outcome": "no_session",
        "reason": state.off_reason,
    }


def test_a_first_tick_that_failed_gives_its_error_as_the_reason(
    store_path: Path, tmp_path: Path
) -> None:
    down = HubUnreachableError("the hub at x does not answer")
    state, deps, _ = setup(store_path, tmp_path, errors=[down])

    result = _tick_then_call(state, deps, WORKING)

    content: dict[str, Any] | None = result.structured_content
    assert content is not None
    assert content["outcome"] == "no_session"
    assert "HubUnreachableError" in content["reason"]


def test_a_session_whose_row_is_gone_says_the_next_tick_lists_it(
    store_path: Path, tmp_path: Path
) -> None:
    state, deps, _ = setup(store_path, tmp_path)

    async def main() -> types.CallToolResult:
        await run_tick(
            deps,
            state,
            RecordingOutbound(),
            lambda: eventually(replied(state), "a reply came"),
        )
        with open_local_store(store_path) as store, store.write() as transaction:
            transaction.execute("DELETE FROM sessions")
        return await call_tool(REPORT_STATE, WORKING, _presence(state, deps))

    assert anyio.run(main).structured_content == {
        "outcome": "no_session",
        "reason": NO_LIVE_ROW_REASON,
    }


@pytest.mark.parametrize(
    ("arguments", "named"),
    [
        ({"state": "idle", "line": MARKER}, "'working' or 'waiting'"),
        ({"state": "working", "line": " \n "}, "line must not be blank"),
        ({"state": "working"}, "line: Field required"),
        ({**WORKING, "directory": "/work"}, "directory"),
        (None, "state: Field required"),
    ],
)
def test_a_bad_call_is_rejected_and_writes_nothing(
    store_path: Path,
    tmp_path: Path,
    arguments: Mapping[str, object] | None,
    named: str,
) -> None:
    state, deps, _ = setup(store_path, tmp_path)

    result = _tick_then_call(state, deps, arguments)

    assert result.is_error is False
    content: dict[str, Any] | None = result.structured_content
    assert content is not None
    assert content["outcome"] == "rejected"
    assert any(named in problem for problem in content["problems"])
    assert MARKER not in str(content)
    assert _reported(store_path, state) is None


def test_a_hub_that_does_not_answer_is_an_error_saying_to_carry_on(
    store_path: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    state, deps, opener = setup(store_path, tmp_path)

    async def main() -> types.CallToolResult:
        scenario: Callable[[], Awaitable[None]] = lambda: eventually(  # noqa: E731
            replied(state), "a reply came"
        )
        await run_tick(deps, state, RecordingOutbound(), scenario)
        opener.errors.append(HubUnreachableError("the hub at x does not answer"))
        opens = opener.opens
        result = await call_tool(REPORT_STATE, WORKING, _presence(state, deps))
        assert opener.opens == opens + 1
        return result

    result = anyio.run(main)

    assert result.is_error is True
    assert _text(result).startswith("HubUnreachableError: the hub at x")
    assert "carry on with the work" in _text(result)
    assert MARKER not in caplog.text
