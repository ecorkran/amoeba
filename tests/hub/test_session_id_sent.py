"""The session id that goes with ``inbox`` and ``reply`` (slice 386, D3): sent beside
the document by an MCP server's call, never by a command, and read by the hub."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from store.decision_support import CORE
from user_configs import example_config_text

from amoeba import wiring, wiring_door, wiring_gather
from amoeba.cli import main as cli
from amoeba.cli.parser import build_parser
from amoeba.config.home import config_path
from amoeba.hub.call_sessions import SESSION_CALLS
from amoeba.operations import served
from amoeba.operations.here_document import HereCaller
from amoeba.operations.names import Door, OperationName
from amoeba.wire.protocol import (
    HEADER_CLIENT_VERSION,
    HERE_BODY_KEY,
    SESSION_BODY_KEY,
    DoneReply,
    RefusalCode,
    RefusedReply,
)
from hub.call_support import HubRig, build_rig, result_of
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader
from hub.session_door_support import serving_hub

SESSION_ID = "ab" * 16
CALLER = HereCaller(project_id=CORE)
REPLY = {"id": "ask-1", "action": "accept"}
TOLD = {OperationName.INBOX: {}, OperationName.REPLY: REPLY}


@pytest.fixture(autouse=True)
def _config(monkeypatch: pytest.MonkeyPatch) -> None:
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(example_config_text(), encoding="utf-8")

    def gathered(_directory: Path, _run: object) -> HereCaller:
        return CALLER

    monkeypatch.setattr(wiring_gather, "gather_caller", gathered)


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with serving_hub(tmp_path) as serving:
        yield serving


@pytest.fixture
def sent(hub: InProcessHub, monkeypatch: pytest.MonkeyPatch) -> list[dict[str, object]]:
    """The body keys of every door call this machine makes, once it has joined."""
    wiring_door.join(
        hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=True
    )
    bodies: list[dict[str, object]] = []
    real_call = wiring_door.call

    def recording(*args: Any, extra: dict[str, object], **kwargs: Any) -> Any:
        bodies.append(extra)
        return real_call(*args, extra=extra, **kwargs)

    monkeypatch.setattr(wiring_door, "call", recording)
    return bodies


@pytest.mark.parametrize("name", list(TOLD), ids=lambda name: name.value)
def test_a_servers_call_carries_its_session_id_beside_the_caller(
    sent: list[dict[str, object]], tmp_path: Path, name: OperationName
) -> None:
    wiring.invoke(
        name,
        TOLD[name],
        tmp_path,
        Door.MCP,
        after_step=False,
        session_id=SESSION_ID,
    )

    (body,) = sent
    assert body == {
        HERE_BODY_KEY: CALLER.model_dump(),
        SESSION_BODY_KEY: SESSION_ID,
    }


@pytest.mark.parametrize(
    "argv", [["inbox"], ["reply", "ask-1", "accept"]], ids=["inbox", "reply"]
)
def test_a_command_sends_no_session(
    sent: list[dict[str, object]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    argv: list[str],
) -> None:
    monkeypatch.chdir(tmp_path)

    cli.main(argv)

    assert list(sent[0]) == [HERE_BODY_KEY]


@pytest.mark.parametrize("name", list(TOLD), ids=lambda name: name.value)
def test_with_no_hub_the_operation_gets_the_servers_session(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, name: OperationName
) -> None:
    seen: list[str | None] = []
    entry = served.SERVED[name.value]

    def recording(
        store: Any, document: object, edges: Any, values: served.ClientValues
    ) -> Any:
        seen.append(values.session_id)
        return entry.run(store, document, edges, values)

    monkeypatch.setitem(
        served.SERVED,
        name.value,
        served.ServedOperation(
            recording, entry.result_type, entry.needs_config, entry.gathers
        ),
    )

    for session_id in (SESSION_ID, None):
        wiring.invoke(name, TOLD[name], tmp_path, Door.MCP, session_id=session_id)

    assert seen == [SESSION_ID, None]


@pytest.mark.parametrize("name", list(TOLD), ids=lambda name: name.value)
def test_a_session_written_into_the_document_is_malformed(
    tmp_path: Path, name: OperationName
) -> None:
    rig: HubRig = build_rig(tmp_path / "hub")
    for key in ("session", "session_id"):
        done = result_of(
            rig.call(
                name.value,
                {**TOLD[name], key: SESSION_ID},
                call_id=f"call-{key}",
                extra={HERE_BODY_KEY: CALLER.model_dump()},
            )
        )
        assert isinstance(done, DoneReply)
        assert done.result["rejection"] == "malformed"


@pytest.mark.parametrize(
    "argv", [["inbox"], ["reply", "ask-1", "accept"]], ids=["inbox", "reply"]
)
def test_no_option_of_the_two_commands_names_a_session(argv: list[str]) -> None:
    parsed = vars(build_parser().parse_args(argv))

    assert not [name for name in parsed if "session" in name]


@pytest.mark.parametrize("name", list(TOLD), ids=lambda name: name.value)
def test_the_hub_refuses_a_malformed_id_and_a_good_one_updates_the_machine(
    tmp_path: Path, name: OperationName
) -> None:
    assert name.value not in SESSION_CALLS
    rig: HubRig = build_rig(tmp_path / "hub")
    here: dict[str, object] = {HERE_BODY_KEY: CALLER.model_dump()}

    refused = result_of(
        rig.call(name.value, TOLD[name], extra={**here, SESSION_BODY_KEY: "x"})
    )
    done = result_of(
        rig.call(
            name.value,
            TOLD[name],
            call_id="call-2",
            headers={HEADER_CLIENT_VERSION: "7.7.7"},
            extra={**here, SESSION_BODY_KEY: SESSION_ID},
        )
    )

    assert isinstance(refused, RefusedReply)
    assert refused.code is RefusalCode.MALFORMED_CALL
    assert isinstance(done, DoneReply)
    assert rig.rows("SELECT client_version FROM machines WHERE name = 'alpha'") == [
        ("7.7.7",)
    ]
