"""Only the page writes as the user: no command, tool or machine call has its calls
(slice 386, D1; ``give_mandate``, slice 325, D3)."""

from __future__ import annotations

from pathlib import Path

import pytest
from hub.call_support import build_rig, result_of

from amoeba.cli.parser import build_parser
from amoeba.mcp.session_tools import REPORT_STATE_TOOL
from amoeba.mcp.tools import TOOLS
from amoeba.operations.names import OperationName
from amoeba.operations.page_calls import (
    CANCEL_MESSAGE,
    GIVE_MANDATE,
    PAGE_CALLS,
    WRITE_TO_SESSION,
)
from amoeba.wire.protocol import (
    SERVED_OPERATIONS,
    STEP_CALLS,
    RefusalCode,
    RefusedReply,
)

PAGE_ONLY = (WRITE_TO_SESSION, CANCEL_MESSAGE, GIVE_MANDATE)


@pytest.mark.parametrize("name", PAGE_ONLY)
def test_no_tool_step_or_served_operation_has_the_name(name: str) -> None:
    assert name in PAGE_CALLS
    assert name not in SERVED_OPERATIONS
    assert name not in STEP_CALLS
    assert name not in {operation.value for operation in OperationName}
    published = {spec.name.value for spec in TOOLS} | {REPORT_STATE_TOOL.name}
    assert name not in published


@pytest.mark.parametrize("name", PAGE_ONLY)
def test_no_command_has_the_name(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    for command in (name, name.replace("_", "-")):
        with pytest.raises(SystemExit):
            build_parser().parse_args([command])
        assert "invalid choice" in capsys.readouterr().err


@pytest.mark.parametrize("name", PAGE_ONLY)
def test_the_machine_door_does_not_serve_it(tmp_path: Path, name: str) -> None:
    reply = result_of(build_rig(tmp_path / "hub").call(name, {}))

    assert isinstance(reply, RefusedReply)
    assert reply.code is RefusalCode.NOT_SERVED


def test_every_other_page_call_is_an_operation_of_its_own() -> None:
    operations = {operation.value for operation in OperationName}

    assert set(PAGE_CALLS) - operations == set(PAGE_ONLY)
