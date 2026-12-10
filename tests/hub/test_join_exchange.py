"""The hub's join exchange, at handler level (slice 270, D1 and D4)."""

from __future__ import annotations

import hashlib
import logging
import threading
import time
from datetime import timedelta
from functools import cache
from pathlib import Path

import pytest

from amoeba.hub.call_refusals import CallReply
from amoeba.hub.calls import CALL_ORDER
from amoeba.hub.join_exchange import (
    JOIN_REFUSED_MESSAGE,
    MACHINE_SLOT,
    JoinPost,
    handle_join,
)
from amoeba.store.machine_invites import read_invite, set_invite
from amoeba.store.machines import hash_token, machine_for_token, write_closed_mark
from amoeba.store.set_aside import clear_loading_mark
from amoeba.store.store import Store
from amoeba.store.vocabulary import ClosedMarkReason
from amoeba.wire.join_code import (
    INVITE_WRONG_TRIES_MAX,
    JoinRequest,
    client_proof,
    derive_key,
    hub_proof,
)
from amoeba.wire.protocol import (
    HEADER_DOOR_VERSION,
    DoneReply,
    RefusalCode,
    RefusedReply,
)
from amoeba.wire.times import DOOR_VERSION
from hub.call_support import NOW, HubRig, build_rig, result_of

CERTIFICATE_PEM = (
    Path(__file__).parent.parent / "fixtures" / "join" / "hub_certificate.pem"
).read_text()

CODE = "K7QM3XRT"
WRONG = "AAAAAAAA"
NONCE = bytes(range(32))
MINUTES = 10


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path / "hub")


@cache
def _key(code: str, machine: str) -> bytes:
    return derive_key(code, machine, CERTIFICATE_PEM)


def _invite(rig: HubRig, machine: str, code: str = CODE) -> None:
    with rig.open_store() as store, store.write() as transaction:
        set_invite(
            transaction,
            machine,
            _key(code, machine),
            rig.clock() + timedelta(minutes=MINUTES),
            rig.clock(),
        )


def _post(
    code: str,
    machine: str,
    *,
    as_machine: str | None = None,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
) -> JoinPost:
    request = JoinRequest(
        machine=as_machine or machine,
        nonce=NONCE.hex(),
        proof=client_proof(_key(code, machine), NONCE).hex(),
    )
    return JoinPost(
        headers={HEADER_DOOR_VERSION: str(DOOR_VERSION), **(headers or {})},
        body=request.model_dump_json().encode() if body is None else body,
        peer="127.0.0.1:50000",
    )


def _join(rig: HubRig, post: JoinPost) -> CallReply:
    return handle_join(post, open_store=rig.open_store, clock=rig.clock)


def _refused(reply: CallReply) -> RefusedReply:
    parsed = result_of(reply)
    assert isinstance(parsed, RefusedReply)
    return parsed


def _tries(rig: HubRig, machine: str) -> int:
    with rig.open_store() as store, store.read() as transaction:
        invite = read_invite(transaction, machine)
    assert invite is not None
    return invite.wrong_tries


def _waiting(rig: HubRig, machine: str) -> bool:
    with rig.open_store() as store, store.read() as transaction:
        invite = read_invite(transaction, machine)
    return invite is not None and invite.key is not None


def _causes(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [
        word.removeprefix("cause=")
        for record in caplog.records
        for word in record.getMessage().split()
        if word.startswith("cause=")
    ]


def test_the_right_proof_gets_a_token_the_hub_stored_and_its_own_proof(
    rig: HubRig,
) -> None:
    _invite(rig, "gamma")

    reply = _join(rig, _post(CODE, "gamma"))

    done = result_of(reply)
    assert isinstance(done, DoneReply)
    token = str(done.result["token"])
    assert done.result["hub_proof"] == hub_proof(_key(CODE, "gamma"), NONCE).hex()
    with rig.open_store() as store, store.read() as transaction:
        assert machine_for_token(transaction, hash_token(token)) is not None
    assert not _waiting(rig, "gamma")
    assert _tries(rig, "gamma") == 0


def test_a_right_proof_for_one_machine_sent_with_another_name_is_refused(
    rig: HubRig,
) -> None:
    _invite(rig, "gamma")

    # `beta` has no code waiting: refused, and no try is counted anywhere.
    reply = _join(rig, _post(CODE, "gamma", as_machine="beta"))
    assert _refused(reply).code is RefusalCode.JOIN_REFUSED
    assert _tries(rig, "beta") == 0
    assert _tries(rig, "gamma") == 0

    # With a code waiting for `beta`, the same proof is a wrong try for `beta` only.
    _invite(rig, "beta", "BBBBBBBB")
    reply = _join(rig, _post(CODE, "gamma", as_machine="beta"))
    assert _refused(reply).code is RefusalCode.JOIN_REFUSED
    assert _tries(rig, "beta") == 1
    assert _tries(rig, "gamma") == 0


def test_the_fifth_wrong_try_clears_the_code_and_the_sixth_is_refused(
    rig: HubRig, caplog: pytest.LogCaptureFixture
) -> None:
    _invite(rig, "gamma")
    caplog.set_level(logging.WARNING)

    for _ in range(INVITE_WRONG_TRIES_MAX):
        assert _refused(_join(rig, _post(WRONG, "gamma"))).code is (
            RefusalCode.JOIN_REFUSED
        )
    assert not _waiting(rig, "gamma")
    sixth = _join(rig, _post(CODE, "gamma"))

    assert _refused(sixth).code is RefusalCode.JOIN_REFUSED
    assert _causes(caplog) == [
        *["wrong_code"] * (INVITE_WRONG_TRIES_MAX - 1),
        "tries_used_up",
        "no_code",
    ]


@pytest.mark.parametrize("code", [CODE, WRONG])
def test_an_expired_code_is_refused_and_cleared(
    rig: HubRig, caplog: pytest.LogCaptureFixture, code: str
) -> None:
    _invite(rig, "gamma")
    rig.advance(minutes=MINUTES, seconds=1)
    caplog.set_level(logging.WARNING)

    reply = _join(rig, _post(code, "gamma"))

    assert _refused(reply).code is RefusalCode.JOIN_REFUSED
    assert not _waiting(rig, "gamma")
    assert _tries(rig, "gamma") == 0
    assert _causes(caplog) == ["expired"]


def test_a_malformed_body_is_refused_before_any_store_is_read(rig: HubRig) -> None:
    def _fail() -> Store:
        raise AssertionError("the store was opened for a malformed body")

    bodies = [b"not json", b'{"machine": "gamma"}']
    request = JoinRequest(machine="gamma", nonce="ab" * 32, proof="cd" * 32)
    bodies.append(
        request.model_dump_json().replace("ab" * 32, "ab" * 31 + "a").encode()
    )
    bodies.append(b"x" * 100_000)
    for body in bodies:
        reply = handle_join(
            _post(CODE, "gamma", body=body), open_store=_fail, clock=rig.clock
        )
        assert _refused(reply).code is RefusalCode.MALFORMED_CALL


def test_another_door_version_is_refused_and_no_try_is_counted(rig: HubRig) -> None:
    _invite(rig, "gamma")

    reply = _join(rig, _post(WRONG, "gamma", headers={HEADER_DOOR_VERSION: "99"}))

    refused = _refused(reply)
    assert refused.code is RefusalCode.DOOR_VERSION
    assert str(DOOR_VERSION) in refused.message
    assert _tries(rig, "gamma") == 0


def test_a_machine_with_no_code_is_refused_without_a_lock(rig: HubRig) -> None:
    replies: list[RefusalCode] = []
    # The client's scrypt runs here, outside the timed span.
    post = _post(CODE, "alpha")

    def _ask() -> None:
        replies.append(_refused(_join(rig, post)).code)

    started = time.monotonic()
    with CALL_ORDER, rig.open_store() as holder, holder.write():
        asker = threading.Thread(target=_ask)
        asker.start()
        asker.join(timeout=5)
        elapsed = time.monotonic() - started
        assert not asker.is_alive()

    assert replies == [RefusalCode.JOIN_REFUSED]
    assert elapsed < 1.0


def test_two_right_proofs_at_once_give_one_token(rig: HubRig) -> None:
    _invite(rig, "gamma")
    outcomes: list[CallReply] = []
    barrier = threading.Barrier(2)
    post = _post(CODE, "gamma")

    def _try() -> None:
        barrier.wait()
        outcomes.append(_join(rig, post))

    threads = [threading.Thread(target=_try) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    parsed = [result_of(reply) for reply in outcomes]
    assert sum(isinstance(item, DoneReply) for item in parsed) == 1
    refusals = [item for item in parsed if isinstance(item, RefusedReply)]
    assert [item.code for item in refusals] == [RefusalCode.JOIN_REFUSED]


def test_during_the_loading_mark_a_waiting_code_is_kept_and_still_joins(
    rig: HubRig,
) -> None:
    _invite(rig, "gamma")
    with rig.open_store() as store, store.write() as transaction:
        write_closed_mark(transaction, "hub", NOW, ClosedMarkReason.LOADING)

    during = _join(rig, _post(CODE, "gamma"))

    assert _refused(during).code is RefusalCode.HUB_ERROR
    assert _waiting(rig, "gamma")
    clear_loading_mark(rig.layout.store_path)
    assert isinstance(result_of(_join(rig, _post(CODE, "gamma"))), DoneReply)


def test_the_hub_never_stretches_a_code(
    rig: HubRig, monkeypatch: pytest.MonkeyPatch
) -> None:
    _invite(rig, "gamma")
    posts = {
        "no code": _post(CODE, "alpha"),
        "wrong": _post(WRONG, "gamma"),
        "right": _post(CODE, "gamma"),
    }

    def _no_scrypt(*args: object, **kwargs: object) -> bytes:
        raise AssertionError("the hub ran scrypt")

    monkeypatch.setattr(hashlib, "scrypt", _no_scrypt)

    codes = {name: _join(rig, post).status for name, post in posts.items()}

    assert codes == {"no code": 403, "wrong": 403, "right": 200}


def test_the_refusal_text_is_the_same_whatever_the_cause(
    rig: HubRig,
) -> None:
    _invite(rig, "gamma")
    _invite(rig, "delta")
    _invite(rig, "expired")
    rig.advance(seconds=1)
    with rig.open_store() as store, store.write() as transaction:
        set_invite(
            transaction,
            "expired",
            _key(CODE, "expired"),
            rig.clock() - timedelta(seconds=1),
            rig.clock(),
        )
    cases = {
        "ghost": _post(CODE, "ghost"),
        "alpha": _post(CODE, "alpha"),
        "expired": _post(CODE, "expired"),
        "gamma": _post(WRONG, "gamma"),
    }

    messages = {
        name: _refused(_join(rig, post)).message for name, post in cases.items()
    }

    assert messages == {
        name: JOIN_REFUSED_MESSAGE.replace(MACHINE_SLOT, name) for name in cases
    }


def test_the_code_and_the_proof_never_reach_the_log(
    rig: HubRig, caplog: pytest.LogCaptureFixture
) -> None:
    _invite(rig, "gamma")
    caplog.set_level(logging.DEBUG)
    post = _post(WRONG, "gamma")

    _join(rig, post)

    text = "\n".join(record.getMessage() for record in caplog.records)
    assert WRONG not in text
    assert client_proof(_key(WRONG, "gamma"), NONCE).hex() not in text
    assert NONCE.hex() not in text


def test_an_accepted_join_is_logged_with_the_machine_and_never_the_token(
    rig: HubRig, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    _invite(rig, "gamma")

    done = result_of(_join(rig, _post(CODE, "gamma")))

    assert isinstance(done, DoneReply)
    [line] = [r.getMessage() for r in caplog.records if "joined" in r.getMessage()]
    assert "machine=gamma" in line
    assert str(done.result["token"]) not in line
