"""``client.exchange`` against the in-process hub and its stand-ins (slice 270, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from hub.in_process_hub import InProcessHub
from hub.join_relay import FixedJoinServer, JoinRelay
from hub.join_support import code_for, wrong_tries_of
from hub.tls_server import RecordingTlsServer

from amoeba.client import call as call_module
from amoeba.client.errors import (
    HubCertificateError,
    HubRefusedError,
    HubUnreachableError,
    JoinError,
)
from amoeba.client.exchange import exchange
from amoeba.store.machines import hash_token, machine_for_token
from amoeba.wire.join_code import HEX_LENGTH
from amoeba.wire.protocol import RefusalCode, done_reply
from amoeba.wire.times import DoorTimes

SHORT = DoorTimes(
    connect_seconds=1.0, read_seconds=1.0, retry_seconds=0.6, retry_pause_seconds=0.1
)
MACHINE = "desktop"


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub") as running:
        yield running


def _pem(hub: InProcessHub) -> str:
    return hub.cert_path.read_text(encoding="utf-8")


def _knows(hub: InProcessHub, token: str) -> bool:
    with hub.rig.open_store() as store, store.read() as transaction:
        found = machine_for_token(transaction, hash_token(token))
    return found is not None


def test_the_right_code_gives_a_token_the_hub_knows_and_the_same_code_is_refused(
    hub: InProcessHub,
) -> None:
    code = code_for(hub, MACHINE)

    token = exchange(hub.address, MACHINE, code, _pem(hub), SHORT)

    assert _knows(hub, token)
    with pytest.raises(HubRefusedError) as raised:
        exchange(hub.address, MACHINE, code, _pem(hub), SHORT)
    assert raised.value.code is RefusalCode.JOIN_REFUSED
    assert _knows(hub, token)


def test_a_relay_with_its_own_certificate_is_refused_and_one_try_is_counted(
    hub: InProcessHub, tmp_path: Path
) -> None:
    code = code_for(hub, MACHINE)

    with JoinRelay(hub.address, hub.cert_path, tmp_path) as relay:
        with pytest.raises(HubRefusedError) as raised:
            exchange(relay.address, MACHINE, code, relay.cert_pem, SHORT)

    assert raised.value.code is RefusalCode.JOIN_REFUSED
    assert relay.forwarded == 1
    assert wrong_tries_of(hub, MACHINE) == 1


def test_a_server_answering_done_with_a_wrong_hub_proof_is_a_join_error(
    tmp_path: Path,
) -> None:
    reply = done_reply({"token": "t", "hub_proof": "0" * HEX_LENGTH})

    with FixedJoinServer(reply, tmp_path) as server:
        with pytest.raises(JoinError, match="does not know the code"):
            exchange(server.address, MACHINE, "K7QM3XRT", server.cert_pem, SHORT)

    assert len(server.requests) == 1


def test_a_done_result_that_is_not_a_join_result_is_a_join_error(
    tmp_path: Path,
) -> None:
    with FixedJoinServer(done_reply({"other": 1}), tmp_path) as server:
        with pytest.raises(JoinError, match="join result"):
            exchange(server.address, MACHINE, "K7QM3XRT", server.cert_pem, SHORT)

    assert len(server.requests) == 1


def test_a_server_with_no_join_route_is_unreachable_and_names_the_upgrade(
    hub: InProcessHub,
) -> None:
    with RecordingTlsServer(hub.cert_path, hub.key_path) as server:
        with pytest.raises(HubUnreachableError) as raised:
            exchange(server.address, MACHINE, "K7QM3XRT", _pem(hub), SHORT)

    assert server.address in str(raised.value)
    assert "must be upgraded" in str(raised.value)
    assert server.received


def test_another_certificate_at_the_post_is_one_attempt_and_no_try_counted(
    hub: InProcessHub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    code = code_for(hub, MACHINE)
    attempts: list[int] = []
    real_attempt = getattr(call_module, "_attempt")  # noqa: B009

    def counting(*args: Any) -> Any:
        attempts.append(1)
        return real_attempt(*args)

    monkeypatch.setattr(call_module, "_attempt", counting)

    with JoinRelay(hub.address, hub.cert_path, tmp_path) as relay:
        with pytest.raises(HubCertificateError):
            exchange(relay.address, MACHINE, code, _pem(hub), SHORT)

    assert len(attempts) == 1
    assert relay.requests == []
    assert wrong_tries_of(hub, MACHINE) == 0


def test_a_reply_lost_after_the_hub_committed_makes_the_repeat_a_refused_join(
    hub: InProcessHub, tmp_path: Path
) -> None:
    code = code_for(hub, MACHINE)

    with JoinRelay(
        hub.address,
        hub.cert_path,
        tmp_path,
        presents=(hub.cert_path, hub.key_path),
        drop_first_reply=True,
    ) as relay:
        with pytest.raises(HubRefusedError) as raised:
            exchange(relay.address, MACHINE, code, _pem(hub), SHORT)

    assert raised.value.code is RefusalCode.JOIN_REFUSED
    assert relay.forwarded == 2
    rows = hub.rig.rows("SELECT name, token_hash IS NOT NULL FROM machines")
    assert (MACHINE, 1) in rows
