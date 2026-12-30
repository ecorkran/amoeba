"""``call_tool``: results and the error rows of D7 (slice 226, task 5.1)."""

from __future__ import annotations

import json
import logging
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import anyio
import mcp_types as types
import pytest
from cli.cli_support import write_config
from store.case_support import OPENED, case_row, insert_case_row
from store.message_support import seed_members
from store_open import open_local_store

from amoeba import wiring
from amoeba.config.home import store_path
from amoeba.config.user_config import ConfigError
from amoeba.mcp import server
from amoeba.mcp.detached import (
    AmoebaScriptMissing,
    HandlePauseNotStarted,
    StartedCall,
)
from amoeba.mcp.in_process import CallTimedOut
from amoeba.mcp.tools import TOOLS, RunMode, ToolSpec
from amoeba.operations.errors import ContextForgeError
from amoeba.operations.names import OperationName
from amoeba.store.case_values import CaseState
from amoeba.store.errors import StoreBusyError
from amoeba.upstream.squadron.errors import SquadronError
from amoeba.wire.protocol import is_session_id
from amoeba.wiring import DeadlineError
from mcp_server.presence_rig import idle_presence

REJECTED_STYLE_RESULT: dict[str, object] = {"outcome": "rejected", "problems": ["x"]}
STARTED = StartedCall(
    operation=OperationName.HANDLE_PAUSE,
    pid=4242,
    cwd=Path("/tmp/repo"),
    started_at=datetime(2026, 11, 12, 12, 0, tzinfo=UTC),
    stdout_log=Path("/tmp/out.log"),
    stderr_log=Path("/tmp/err.log"),
)
HANDLE_PAUSE_ARGUMENTS: dict[str, object] = {"run_id": "r", "directory": "/tmp/repo"}


def _call(name: str, arguments: Mapping[str, object] | None) -> types.CallToolResult:
    async def run() -> types.CallToolResult:
        return await server.call_tool(name, arguments, idle_presence())

    return anyio.run(run)


def _text(result: types.CallToolResult) -> str:
    (block,) = result.content
    assert isinstance(block, types.TextContent)
    return block.text


class _InProcess:
    """A stand-in for ``run_in_process``: records calls, then returns or raises."""

    def __init__(
        self, *, result: dict[str, object] | None = None, error: Exception | None = None
    ) -> None:
        self.calls: list[tuple[OperationName, object, Path | None]] = []
        self.sessions: list[str | None] = []
        self._result = result
        self._error = error

    async def __call__(
        self,
        spec: ToolSpec,
        document: object,
        directory: Path | None,
        *,
        session_id: str | None = None,
    ) -> dict[str, object]:
        self.calls.append((spec.name, document, directory))
        self.sessions.append(session_id)
        if self._error is not None:
            raise self._error
        assert self._result is not None
        return self._result


class _Detached:
    def __init__(self, *, error: Exception | None = None) -> None:
        self.calls: list[object] = []
        self._error = error

    async def __call__(self, raw: Mapping[str, object] | None) -> StartedCall:
        self.calls.append(raw)
        if self._error is not None:
            raise self._error
        return STARTED


def test_a_rejected_style_result_is_a_normal_result_not_an_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        server, "run_in_process", _InProcess(result=REJECTED_STYLE_RESULT)
    )

    result = _call("mark_read", {"through": "x"})

    assert result.is_error is False
    assert result.structured_content == REJECTED_STYLE_RESULT


def test_structured_content_equals_the_parsed_text_block(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        server, "run_in_process", _InProcess(result=REJECTED_STYLE_RESULT)
    )

    result = _call("mark_read", {"through": 1})

    assert json.loads(_text(result)) == result.structured_content


@pytest.mark.parametrize(
    ("error", "text"),
    [
        (CallTimedOut("status did not finish"), "TimedOut: status did not finish"),
        (DeadlineError("too long"), "DeadlineError: too long"),
        (SquadronError("sq down"), "SquadronError: sq down"),
        (ContextForgeError("cf down"), "ContextForgeError: cf down"),
        (ConfigError("bad key"), "ConfigError: bad key"),
        (StoreBusyError("busy"), "StoreBusyError: busy"),
    ],
    ids=lambda value: type(value).__name__ if isinstance(value, Exception) else None,
)
def test_each_in_process_error_row_is_an_error_with_the_stated_text(
    monkeypatch: pytest.MonkeyPatch, error: Exception, text: str
) -> None:
    monkeypatch.setattr(server, "run_in_process", _InProcess(error=error))

    result = _call("mark_read", {"through": 1})

    assert result.is_error is True
    assert _text(result) == text
    assert result.structured_content is None


def test_a_request_error_is_an_error_naming_the_field() -> None:
    result = _call("status", {"program": "x"})

    assert result.is_error is True
    assert _text(result).startswith("RequestError: directory")


def test_a_relative_handle_pause_directory_is_refused_by_the_one_validator(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    started: list[object] = []

    def recording_start(*arguments: object) -> None:
        started.append(arguments)

    monkeypatch.setattr(wiring, "start_child", recording_start)

    result = _call("handle_pause", {"run_id": "r", "directory": "relative/path"})

    assert result.is_error is True
    assert _text(result).startswith("RequestError: directory")
    assert started == []


@pytest.mark.parametrize(
    ("error", "text"),
    [
        (HandlePauseNotStarted("cannot start"), "HandlePauseNotStarted: cannot start"),
        (AmoebaScriptMissing("no script"), "AmoebaScriptMissing: no script"),
    ],
    ids=["launch-failure", "script-missing"],
)
def test_a_failed_detached_start_is_an_error(
    monkeypatch: pytest.MonkeyPatch, error: Exception, text: str
) -> None:
    monkeypatch.setattr(server, "start_handle_pause", _Detached(error=error))

    result = _call("handle_pause", HANDLE_PAUSE_ARGUMENTS)

    assert result.is_error is True
    assert _text(result) == text


def test_an_unexpected_exception_is_logged_and_the_server_keeps_serving(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(
        server, "run_in_process", _InProcess(error=RuntimeError("a bug"))
    )

    with caplog.at_level(logging.ERROR, logger=server.__name__):
        failed = _call("mark_read", {"through": 1})
    monkeypatch.setattr(
        server, "run_in_process", _InProcess(result=REJECTED_STYLE_RESULT)
    )
    following = _call("mark_read", {"through": 1})

    assert failed.is_error is True
    assert _text(failed) == "internal error: a bug"
    (record,) = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert record.exc_info is not None and "a bug" in str(record.exc_info[1])
    assert following.is_error is False


def test_an_unknown_tool_name_is_an_error() -> None:
    result = _call("no_such_tool", {})

    assert result.is_error is True
    assert "no_such_tool" in _text(result)


def test_handle_pause_reaches_only_the_detached_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    detached = _Detached()
    in_process = _InProcess(result=REJECTED_STYLE_RESULT)
    monkeypatch.setattr(server, "start_handle_pause", detached)
    monkeypatch.setattr(server, "run_in_process", in_process)

    result = _call("handle_pause", HANDLE_PAUSE_ARGUMENTS)

    assert detached.calls == [HANDLE_PAUSE_ARGUMENTS]
    assert in_process.calls == []
    assert result.is_error is False
    assert result.structured_content == STARTED.model_dump(mode="json")


def test_an_in_process_tool_reaches_only_the_in_process_runner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    detached = _Detached()
    in_process = _InProcess(result=REJECTED_STYLE_RESULT)
    monkeypatch.setattr(server, "start_handle_pause", detached)
    monkeypatch.setattr(server, "run_in_process", in_process)

    _call("answer", {"run_id": "r", "text": "yes"})

    assert in_process.calls == [
        (OperationName.ANSWER, {"run_id": "r", "text": "yes"}, None)
    ]
    assert detached.calls == []


@pytest.mark.parametrize(
    "name",
    [tool.name for tool in TOOLS if tool.mode is RunMode.IN_PROCESS],
    ids=lambda name: name.value,
)
def test_only_inbox_and_reply_are_told_which_session_is_calling(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, name: OperationName
) -> None:
    in_process = _InProcess(result=REJECTED_STYLE_RESULT)
    monkeypatch.setattr(server, "run_in_process", in_process)
    (spec,) = (tool for tool in TOOLS if tool.name is name)
    arguments = {"directory": str(tmp_path)} if spec.takes_directory else {}

    async def run() -> str:
        presence = idle_presence()
        result = await server.call_tool(name.value, arguments, presence)
        assert result.is_error is False, result
        return presence.state.session_id

    session_id = anyio.run(run)

    told = name in {OperationName.INBOX, OperationName.REPLY}
    assert in_process.sessions == [session_id if told else None]
    assert is_session_id(session_id)


@pytest.mark.parametrize("name", ["inbox", "reply"])
def test_no_argument_of_the_two_tools_names_a_session(name: str) -> None:
    """386 D3: the server says which session it is, and an agent cannot."""
    (tool,) = (tool for tool in server.published_tools() if tool.name == name)

    assert not [key for key in tool.input_schema["properties"] if "session" in key]


def test_a_decided_case_is_listed_until_it_is_marked_read() -> None:
    """On the real in-process runner and a real store (slice 320, D6)."""
    basis = {
        "kind": "standing",
        "number": 4,
        "given_at": OPENED,
        "text": "Review first.",
        "question": None,
        "path": None,
    }
    with open_local_store(store_path()) as store, store.write() as transaction:
        seed_members(transaction, "consumer")
        insert_case_row(
            transaction,
            case_row(CaseState.SETTLED, based_on=json.dumps([basis])),
        )

    listed = _structured(_call("decisions", {}))
    marked = _structured(
        _call("mark_read", {"cases_through": listed["cases_read_through"]})
    )
    after = _structured(_call("decisions", {}))

    (case,) = listed["cases"]
    assert (case["decision"], case["based_on"]) == ("Use the second.", [basis])
    assert (marked["outcome"], marked["cases_current"]) == ("moved", 1)
    assert (after["cases"], after["cases_marker"]) == ([], 1)


def test_the_activity_lists_a_case_and_gives_its_record() -> None:
    """On the real in-process runner and a real store (slice 320, D7)."""
    write_config()
    with open_local_store(store_path()) as store, store.write() as transaction:
        seed_members(transaction, "consumer")
        insert_case_row(transaction, case_row(CaseState.SETTLED))

    (line,) = _structured(_call("activity", {"kind": "case"}))["lines"]
    shown = _structured(_call("activity", {"record": f"case:{line['id']}"}))

    assert (line["event"], line["text"]) == ("case_opened", "Use the second.")
    case = shown["record"]["case"]
    assert (case["asked"], case["decision"]) == (line["about"], line["text"])
    assert case["message"] == "There are two. Which one should I take?"


def _structured(result: types.CallToolResult) -> dict[str, Any]:
    assert not result.is_error, _text(result)
    assert result.structured_content is not None
    return dict(result.structured_content)
