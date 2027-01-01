"""The tools ``carry_on`` and ``carry_stop`` (slice 325): their schemas, and both called
through the server."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any, cast

import anyio
import pytest
from operations.carry_rig import CarryRig, rig_at_home

from amoeba.mcp import server
from amoeba.mcp.mandate_tools import MANDATE_TOOLS
from amoeba.mcp.tool_spec import RunMode, ToolSpec
from amoeba.mcp.tools import TOOLS, input_schema
from amoeba.operations.mandate_models import END_YOUR_TURN
from amoeba.operations.names import OperationName
from mcp_server.presence_rig import idle_presence


def _spec(name: OperationName) -> ToolSpec:
    (spec,) = (tool for tool in TOOLS if tool.name is name)
    return spec


def _call(name: OperationName, arguments: Mapping[str, object]) -> dict[str, Any]:
    async def run() -> object:
        result = await server.call_tool(name.value, arguments, idle_presence())
        assert not result.is_error, result.content
        return result.structured_content

    return cast("dict[str, Any]", anyio.run(run))


@pytest.fixture
def rig(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[CarryRig]:
    yield from rig_at_home(tmp_path, monkeypatch)


def test_both_are_offered_and_run_in_the_server() -> None:
    names = {tool.name for tool in MANDATE_TOOLS}

    assert names == {OperationName.CARRY_ON, OperationName.CARRY_STOP}
    assert {_spec(name).mode for name in names} == {RunMode.IN_PROCESS}


def test_carry_on_takes_the_checkout_and_what_the_user_said() -> None:
    schema = input_schema(_spec(OperationName.CARRY_ON))

    assert set(schema["properties"]) == {
        "directory",
        "initiative",
        "said",
        "order",
        "stops",
        "through",
        "last_slice",
        "conditions",
    }
    assert set(schema["required"]) == {"directory", "initiative", "said"}
    # Only Amoeba marks a stop as passed.
    assert set(schema["$defs"]["StopNamed"]["properties"]) == {"slice", "phase"}


def test_carry_stop_takes_the_number_alone() -> None:
    schema = input_schema(_spec(OperationName.CARRY_STOP))

    assert set(schema["properties"]) == {"mandate"}


def test_a_session_gives_a_mandate_and_stops_it(rig: CarryRig) -> None:
    number = rig.say("entry-1", "Carry on with 100, each slice end to end.")

    given = _call(
        OperationName.CARRY_ON,
        {
            "directory": str(rig.plan.repo),
            "initiative": 100,
            "said": [number],
            "order": "slices",
            "stops": [{"slice": 102}],
        },
    )

    assert (given["outcome"], given["next"]) == ("given", END_YOUR_TURN)
    assert given["mandate"]["given_via"] == "mcp"
    stopped = _call(OperationName.CARRY_STOP, {"mandate": given["mandate"]["mandate"]})
    assert (stopped["outcome"], stopped["mandate"]["ended_via"]) == ("stopped", "mcp")


def test_a_rejection_is_a_result_with_its_code(rig: CarryRig) -> None:
    rejected = _call(
        OperationName.CARRY_ON,
        {"directory": str(rig.plan.repo), "initiative": 100, "said": [77]},
    )

    assert (rejected["outcome"], rejected["rejection"]) == ("rejected", "order_missing")
