"""Mandates through a real hub, from two machines (slice 325): given on one, listed and
stopped on the other; one claim for a step, whichever machine asks; and a machine from
the release before."""

from __future__ import annotations

import json
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from threading import Barrier
from typing import Any, Final

import pytest
from cf_stub import PROJECT_ENV
from looking_claude import Script, write_looking_claude
from operations.carry_rig import SLICES
from operations.case_steps_support import CONVERSATION
from operations.mandate_looks import PLAN
from operations.plan_rig import PlanRig
from store.decision_support import CORE

from amoeba import wiring_steps
from amoeba.cli.main import EXIT_ERROR, EXIT_OK, main
from amoeba.client import call as client_call
from amoeba.client.errors import HubRefusedError, HubUnreachableError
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
HE_SAID: Final = "carry on with 100, each slice end to end"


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


def _say(machines: Machines, token: str, words: str = HE_SAID) -> int:
    """The user's words in the session on alpha's checkout; their number."""
    said = _call(
        machines,
        "said_record",
        {
            "session_id": CONVERSATION,
            "here": {"project_id": CORE},
            "directory": "/work",
            "entry": {
                "entry_uuid": "entry-1",
                "text": words,
                "text_cut": False,
                "question": None,
                "question_cut": False,
            },
        },
        token,
        "say",
    )
    number = said["number"]
    assert isinstance(number, int)
    return number


def _give(machines: Machines, token: str) -> None:
    """A mandate for the member that alpha's checkout is of."""
    number = _say(machines, token)
    given = _call(
        machines,
        "mandate_give",
        {
            "here": {"project_id": CORE},
            "said": [number],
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
    tokens = {name: _token(machines, name) for name in (ALPHA, BETA)}
    _give(machines, tokens[ALPHA])
    together = Barrier(len(tokens))

    def ask(name: str) -> MandateNextReply:
        together.wait()
        document = _next_document()
        result = _call(machines, "mandate_next", document, tokens[name], name)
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


def _amoeba(machines: Machines, name: str, *argv: str) -> tuple[int, str]:
    """A command on machine ``name``."""
    with machines.on(name):
        code = main(list(argv))
    return code, machines.capsys.readouterr().out


@pytest.fixture
def plan(
    machines: Machines, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> PlanRig:
    """The plan in the working directory, whose project is alpha's member, and a model
    that finds the order in the user's words."""
    rig = PlanRig(tmp_path, monkeypatch)
    rig.slice(100)
    rig.slice(101)
    monkeypatch.setenv(PROJECT_ENV, CORE)
    monkeypatch.chdir(rig.repo)
    script = Script(orders=SLICES)
    write_looking_claude(tmp_path / "bin", tmp_path / "asked.txt", script)
    return rig


@pytest.mark.usefixtures("plan")
def test_what_one_machine_gives_the_other_lists_and_stops(machines: Machines) -> None:
    number = _say(machines, _token(machines, ALPHA))

    given = _amoeba(
        machines, ALPHA, "carry-on", "100", "--said", str(number), "--order", "slices"
    )

    assert given[0] == EXIT_OK
    assert given[1].startswith("given: 100")
    code, out = _amoeba(machines, BETA, "list", "mandates", "-j")
    (shown,) = json.loads(out)["mandates"]
    assert (code, shown["words"], shown["machine"], shown["steps_left"]) == (
        EXIT_OK,
        HE_SAID,
        ALPHA,
        6,
    )
    stopped = _amoeba(machines, BETA, "carry-stop", "1")
    assert (stopped[0], stopped[1].startswith("stopped: 100")) == (EXIT_OK, True)
    assert machines.hub.rig.rows("SELECT state, ended_via FROM mandates") == [
        ("ended", "cli")
    ]


@pytest.mark.usefixtures("plan")
def test_a_hub_that_is_down_fails_the_call_and_records_nothing_here(
    machines: Machines, monkeypatch: pytest.MonkeyPatch
) -> None:
    number = _say(machines, _token(machines, ALPHA))
    argv = ("carry-on", "100", "--said", str(number), "--order", "slices")

    def down(*_: object, **__: object) -> None:
        raise HubUnreachableError("the hub does not answer")

    with monkeypatch.context() as patch:
        patch.setattr(wiring_steps, "call", down)
        failed = _amoeba(machines, ALPHA, *argv)

    assert failed == (EXIT_ERROR, "")
    assert machines.hub.rig.rows("SELECT mandate_id FROM mandates") == []
    assert _amoeba(machines, ALPHA, *argv)[0] == EXIT_OK
