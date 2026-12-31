"""Mandates through a real hub, from two machines (slice 325): one claim for a step,
whichever machine asks, and a machine from the release before."""

from __future__ import annotations

from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from threading import Barrier
from typing import Any, Final

import pytest
from operations.case_steps_support import CONVERSATION
from operations.mandate_looks import PLAN
from store.decision_support import CORE

from amoeba.client import call as client_call
from amoeba.client.errors import HubRefusedError
from amoeba.operations.steps.models_mandates import (
    MANDATE_LOOK,
    MandateLookRequest,
    MandateNextReply,
    NextOutcome,
)
from amoeba.wire.protocol import UPGRADE_COMMAND, DoneReply
from amoeba.wiring_steps import DoorSteps, LastReply, take_work_keys
from hub.call_support import result_of
from hub.in_process_hub import InProcessHub
from hub.join_support import joined_token
from hub.test_cases_across_machines import ALPHA, BETA, Machines

#: The door version of the release before mandates.
BEFORE_MANDATES: Final = 14


@pytest.fixture
def machines(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> Iterator[Machines]:
    with InProcessHub(tmp_path / "hub") as hub:
        hub.rig.follows = lambda: datetime.now(UTC)
        both = Machines(tmp_path, hub, monkeypatch, capsys)
        both.join(ALPHA)
        both.join(BETA)
        yield both


def _token(machines: Machines, name: str) -> str:
    with machines.on(name):
        return joined_token()


def _call(
    machines: Machines, name: str, document: dict[str, Any], token: str, call_id: str
) -> dict[str, object]:
    reply = result_of(
        machines.hub.rig.call(name, document, token=token, call_id=call_id)
    )
    assert isinstance(reply, DoneReply), reply
    take_work_keys(reply.result, LastReply())
    return reply.result


def _give(machines: Machines, token: str) -> None:
    """A mandate for the member that alpha's checkout is of."""
    here = {"project_id": CORE}
    said = _call(
        machines,
        "said_record",
        {
            "session_id": CONVERSATION,
            "here": here,
            "directory": "/work",
            "entry": {
                "entry_uuid": "entry-1",
                "text": "carry on with 100, each slice end to end",
                "text_cut": False,
                "question": None,
                "question_cut": False,
            },
        },
        token,
        "say",
    )
    given = _call(
        machines,
        "mandate_give",
        {
            "here": here,
            "said": [said["number"]],
            "parts": {"initiative": 100, "order": "slices"},
            "steps_left": 6,
            "via": "mcp",
        },
        token,
        "give",
    )
    assert given["refused"] is None


def _next_document() -> dict[str, Any]:
    return {
        "conversation": CONVERSATION,
        "mandate": 1,
        "plan": PLAN.model_dump(mode="json"),
        "reading": None,
        "read": {"entry": "entry-1", "page_said": 1},
        "wrote_after": False,
        "agent_said": None,
    }


def test_of_two_machines_that_ask_at_once_one_claims_the_step(
    machines: Machines,
) -> None:
    tokens = [_token(machines, name) for name in (ALPHA, BETA)]
    _give(machines, tokens[0])
    together = Barrier(len(tokens))

    def ask(token: str) -> MandateNextReply:
        together.wait()
        result = _call(machines, "mandate_next", _next_document(), token, token)
        return MandateNextReply.model_validate(result)

    with ThreadPoolExecutor(len(tokens)) as pool:
        replies = list(pool.map(ask, tokens))

    # The second is told the same step, as after a lost reply: its command names the
    # same run, which Squadron starts once.
    assert [reply.outcome for reply in replies] == [NextOutcome.STEP] * 2
    assert replies[0].step == replies[1].step
    assert machines.hub.rig.rows("SELECT state, given FROM mandate_steps") == [
        ("claimed", 2)
    ]


def test_a_machine_from_before_mandates_is_refused_and_told_to_upgrade(
    machines: Machines, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(client_call, "DOOR_VERSION", BEFORE_MANDATES)
    request = MandateLookRequest(conversation=CONVERSATION)

    with machines.on(ALPHA), pytest.raises(HubRefusedError) as refused:
        DoorSteps(LastReply()).run(MANDATE_LOOK, request)

    assert str(BEFORE_MANDATES) in str(refused.value)
    assert UPGRADE_COMMAND in str(refused.value)
