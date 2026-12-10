"""`join` and `leave` against the in-process hub (slice 260, D3, D4; slice 270)."""

from __future__ import annotations

import shutil
import stat
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from hub_fixture import FIRST, SECOND, two_machine_hub
from store.decision_support import CORE
from store.question_support import KEY, NOW, waiting_question

from amoeba import wiring
from amoeba.cli.main import EXIT_ERROR, EXIT_OK, main
from amoeba.client import join as client_join_module
from amoeba.client.client_file import ClientFile, load_client_file, write_client_file
from amoeba.client.errors import (
    ClientFileError,
    HubCertificateError,
    HubRefusedError,
    HubUnreachableError,
    JoinError,
)
from amoeba.hub import admin
from amoeba.operations.answer import AnswerOutcome, AnswerResult
from amoeba.operations.names import Door, OperationName
from amoeba.operations.prune import PRUNE_MARKER_NAME
from amoeba.store.machines import hash_token, machine_for_token
from amoeba.store.questions import insert_question
from amoeba.wire import address as address_module
from amoeba.wire.join_code import HEX_LENGTH, INVITE_WRONG_TRIES_MAX
from amoeba.wire.protocol import RefusalCode, done_reply
from amoeba.wiring_door import join, join_address, leave
from hub.call_support import BETA_TOKEN, machine_with_token
from hub.in_process_hub import InProcessHub
from hub.join_relay import FixedJoinServer, JoinRelay
from hub.join_support import (
    client_layout,
    code_for,
    code_reader,
    files_of,
    join_words,
    make_local_store,
    program_ids,
    wrong_tries_of,
)

WRONG_CODE = "00000000"
CODE_USED = "The code was used. Run `amoeba hub invite alpha` on the hub"


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub") as running:
        yield running


def _joined(hub: InProcessHub, machine: str = "alpha") -> ClientFile:
    layout = client_layout()
    join(hub.address, machine, code_reader(hub, machine), set_aside_local=False)
    return load_client_file(layout.client_file, layout.pinned_cert)


def _reader_of(code: str) -> Callable[[], str]:
    return lambda: code


def _snapshot() -> tuple[bytes, bytes]:
    layout = client_layout()
    return layout.client_file.read_bytes(), layout.pinned_cert.read_bytes()


def test_join_writes_a_0600_client_file_named_by_hello_and_saves_the_certificate(
    hub: InProcessHub,
) -> None:
    layout = client_layout()

    report = join(
        hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False
    )

    assert report.machine == "alpha"
    assert stat.S_IMODE(layout.client_file.stat().st_mode) == 0o600
    loaded = load_client_file(layout.client_file, layout.pinned_cert)
    assert (loaded.address, loaded.machine) == (hub.address, "alpha")
    assert hub.rig.machine(loaded.token) is not None
    assert layout.pinned_cert.read_text(encoding="utf-8") == hub.cert_path.read_text(
        encoding="utf-8"
    )
    assert wiring.invoke(OperationName.DECISIONS, {}, None, Door.CLI) is not None


def test_a_code_typed_in_lower_case_without_a_hyphen_and_no_port_joins(
    hub: InProcessHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(address_module, "DEFAULT_HUB_PORT", hub.port)
    code = code_for(hub, "alpha")
    layout = client_layout()

    exit_code = main(
        ["join", "127.0.0.1", "--id", "alpha", "--code", code.lower(), "-j"]
    )

    assert exit_code == EXIT_OK, capsys.readouterr().err
    loaded = load_client_file(layout.client_file, layout.pinned_cert)
    assert loaded.address == f"127.0.0.1:{hub.port}"


def test_the_two_machine_fixture_joins_by_code_and_its_next_call_is_served(
    tmp_path: Path,
) -> None:
    with two_machine_hub(tmp_path) as fixture:
        for name in (FIRST, SECOND):
            home = fixture.clients[name].home
            assert stat.S_IMODE((home / "client.yaml").stat().st_mode) == 0o600
            assert (home / "pinned-hub-cert.pem").exists()
        done = fixture.clients[FIRST].run("decisions", "-j")

        assert done.code == 0, done.err


def test_a_wrong_code_is_refused_and_five_wrong_tries_spend_the_right_one(
    hub: InProcessHub,
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)
    right = code_for(hub, "alpha")

    for tries in range(1, INVITE_WRONG_TRIES_MAX + 1):
        with pytest.raises(HubRefusedError) as raised:
            join(hub.address, "alpha", _reader_of(WRONG_CODE), set_aside_local=False)
        assert raised.value.code is RefusalCode.JOIN_REFUSED
        if tries < INVITE_WRONG_TRIES_MAX:
            assert wrong_tries_of(hub, "alpha") == tries
    assert files_of(layout.state_home) == before

    with pytest.raises(HubRefusedError) as spent:
        join(hub.address, "alpha", _reader_of(right), set_aside_local=False)

    assert spent.value.code is RefusalCode.JOIN_REFUSED
    assert files_of(layout.state_home) == before


def test_a_used_an_expired_and_a_replaced_code_are_each_refused_the_same_way(
    hub: InProcessHub,
) -> None:
    used = code_for(hub, "alpha")
    join(hub.address, "alpha", _reader_of(used), set_aside_local=False)
    expired = code_for(hub, "alpha", minutes=10)
    hub.rig.advance(minutes=11)
    replaced = code_for(hub, "alpha")
    code_for(hub, "alpha")
    messages: list[str] = []

    for code in (used, expired, replaced):
        with pytest.raises(HubRefusedError) as raised:
            join(hub.address, "alpha", _reader_of(code), set_aside_local=False)
        assert raised.value.code is RefusalCode.JOIN_REFUSED
        messages.append(str(raised.value))

    assert len(set(messages)) == 1


def test_a_relay_with_its_own_certificate_is_refused_and_saves_nothing(
    hub: InProcessHub, tmp_path: Path
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)

    with JoinRelay(hub.address, hub.cert_path, tmp_path) as relay:
        with pytest.raises(HubRefusedError) as raised:
            join(
                relay.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False
            )

    assert raised.value.code is RefusalCode.JOIN_REFUSED
    assert files_of(layout.state_home) == before


def test_a_server_answering_done_with_a_wrong_hub_proof_saves_nothing(
    tmp_path: Path,
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)
    reply = done_reply({"token": "a-token", "hub_proof": "0" * HEX_LENGTH})

    with FixedJoinServer(reply, tmp_path) as server:
        with pytest.raises(JoinError, match="does not know the code"):
            join(server.address, "alpha", _reader_of("K7QM3XRT"), set_aside_local=False)

    assert files_of(layout.state_home) == before


def test_another_certificate_at_the_post_than_at_the_fetch_saves_nothing(
    hub: InProcessHub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)
    code = code_for(hub, "alpha")
    hub_pem = hub.cert_path.read_text(encoding="utf-8")

    def fetched(_address: str, _seconds: float) -> str:
        return hub_pem

    monkeypatch.setattr(client_join_module, "fetch_certificate", fetched)

    with JoinRelay(hub.address, hub.cert_path, tmp_path) as relay:
        with pytest.raises(HubCertificateError):
            join(relay.address, "alpha", _reader_of(code), set_aside_local=False)

    assert relay.requests == []
    assert wrong_tries_of(hub, "alpha") == 0
    assert files_of(layout.state_home) == before


def test_nothing_listening_is_unreachable_and_saves_nothing(hub: InProcessHub) -> None:
    hub.stop()
    layout = client_layout()
    before = files_of(layout.state_home)

    with pytest.raises(HubUnreachableError, match=str(hub.port)):
        join(hub.address, "alpha", _reader_of("K7QM3XRT"), set_aside_local=False)

    assert files_of(layout.state_home) == before


def test_an_invite_for_a_machine_with_a_token_ends_that_token(
    hub: InProcessHub,
) -> None:
    _joined(hub)
    assert wiring.invoke(OperationName.DECISIONS, {}, None, Door.CLI) is not None

    code_for(hub, "alpha")

    with pytest.raises(HubRefusedError) as raised:
        wiring.invoke(OperationName.DECISIONS, {}, None, Door.CLI)
    assert raised.value.code is RefusalCode.BAD_TOKEN


def test_a_code_waiting_for_a_removed_machine_is_refused(hub: InProcessHub) -> None:
    code = code_for(hub, "desktop")
    admin.rm_machine(hub.rig.layout, "desktop", hub.rig.clock())
    layout = client_layout()
    before = files_of(layout.state_home)

    with pytest.raises(HubRefusedError) as raised:
        join(hub.address, "desktop", _reader_of(code), set_aside_local=False)

    assert raised.value.code is RefusalCode.JOIN_REFUSED
    assert files_of(layout.state_home) == before


def _failing_hello(monkeypatch: pytest.MonkeyPatch) -> None:
    def no_reply(*_args: object, **_kwargs: object) -> dict[str, object]:
        raise HubUnreachableError("no reply from the hub (a stand-in for hello)")

    monkeypatch.setattr(client_join_module, "call", no_reply)


def test_a_failing_hello_on_a_new_machine_saves_nothing_and_says_the_code_was_used(
    hub: InProcessHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)
    code = code_for(hub, "alpha")
    _failing_hello(monkeypatch)

    exit_code = main(["join", hub.address, "--id", "alpha", "--code", code])

    assert exit_code == EXIT_ERROR
    lines = capsys.readouterr().err.strip().splitlines()
    assert lines[0].startswith("error: HubUnreachableError:")
    assert lines[-1].startswith(CODE_USED)
    assert files_of(layout.state_home) == before
    assert not layout.pinned_cert.exists()
    assert not layout.client_file.exists()


def test_on_a_joined_machine_a_refused_exchange_and_a_failing_hello_change_nothing(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    _joined(hub)
    before = _snapshot()

    code_for(hub, "alpha")
    with pytest.raises(HubRefusedError):
        join(hub.address, "alpha", _reader_of(WRONG_CODE), set_aside_local=False)
    assert _snapshot() == before

    code = code_for(hub, "alpha")
    _failing_hello(monkeypatch)
    with pytest.raises(HubUnreachableError) as raised:
        join(hub.address, "alpha", _reader_of(code), set_aside_local=False)
    assert any(CODE_USED in note for note in raised.value.__notes__)
    assert _snapshot() == before


def test_a_reply_lost_after_the_hub_committed_saves_nothing_and_a_new_invite_joins(
    hub: InProcessHub, tmp_path: Path
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)
    relay_files = (hub.cert_path, hub.key_path)

    with JoinRelay(
        hub.address,
        hub.cert_path,
        tmp_path,
        presents=relay_files,
        drop_first_reply=True,
    ) as relay:
        with pytest.raises(HubRefusedError) as raised:
            join(
                relay.address,
                "desktop",
                code_reader(hub, "desktop"),
                set_aside_local=False,
            )

    assert raised.value.code is RefusalCode.JOIN_REFUSED
    assert files_of(layout.state_home) == before
    (row,) = [
        r
        for r in admin.machines(hub.rig.layout, hub.rig.clock())
        if r.name == "desktop"
    ]
    assert row.has_token and row.last_called_at is None

    report = join(
        hub.address, "desktop", code_reader(hub, "desktop"), set_aside_local=False
    )

    assert report.machine == "desktop"
    assert layout.client_file.exists()


def test_a_client_joined_before_the_upgrade_is_still_served(hub: InProcessHub) -> None:
    layout = client_layout()
    token = "a-token-issued-before-the-join-by-code-release"
    with hub.rig.open_store() as store, store.write() as transaction:
        machine_with_token(transaction, "alpha", hash_token(token), hub.rig.clock())
    layout.state_home.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(hub.cert_path, layout.pinned_cert)
    write_client_file(
        layout.client_file,
        ClientFile(address=hub.address, machine="alpha", token=token),
    )

    listed = wiring.invoke(OperationName.DECISIONS, {}, None, Door.CLI)

    assert getattr(listed, "outcome").value == "listed"  # noqa: B009


def test_a_rejoin_replaces_the_token(hub: InProcessHub) -> None:
    first = _joined(hub)

    second = _joined(hub, "beta")

    assert (second.machine, first.machine) == ("beta", "alpha")
    assert second.token not in (first.token, BETA_TOKEN)
    assert hub.rig.machine(second.token) is not None


def test_a_local_store_without_the_flag_is_refused_naming_it(
    hub: InProcessHub,
) -> None:
    layout = client_layout()
    store = make_local_store(layout, "demo")

    with pytest.raises(JoinError) as raised:
        join(hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False)

    assert str(store) in str(raised.value)
    assert "--set-aside-local" in str(raised.value)
    assert "your code was not used" in str(raised.value)
    assert not layout.client_file.exists()
    assert program_ids(store) == ["demo"]


def test_address_changes_only_the_address_with_the_hub_stopped(
    hub: InProcessHub,
) -> None:
    layout = client_layout()
    joined = _joined(hub)
    hub.stop()

    changed = join_address("new-host.example:9999")

    loaded = load_client_file(layout.client_file, layout.pinned_cert)
    assert loaded.address == "new-host.example:9999"
    assert (loaded.machine, loaded.token) == (changed.machine, joined.token)


def test_address_with_no_client_file_says_the_machine_is_not_joined() -> None:
    with pytest.raises(JoinError, match="not joined"):
        join_address("new-host.example:9999")


@pytest.mark.parametrize(
    "argv",
    [
        ["join", "--address", "no-port"],
        ["join", "--address", "host:1"],
    ],
)
def test_each_join_error_exits_3_through_the_cli_and_saves_nothing(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)

    code = main(argv)

    assert code == EXIT_ERROR
    assert "JoinError" in capsys.readouterr().err
    assert files_of(layout.state_home) == before


@pytest.mark.parametrize("flag", [False, True])
def test_a_hub_home_refuses_join_and_leaves_its_store_unmarked(
    hub: InProcessHub, flag: bool
) -> None:
    layout = client_layout()
    store = make_local_store(layout, "hub-data")
    layout.hub_file.write_text("bind: x\n", encoding="utf-8")
    before = files_of(layout.state_home)

    with pytest.raises(JoinError, match="hub.yaml"):
        join(hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=flag)

    assert files_of(layout.state_home) == before
    assert program_ids(store) == ["hub-data"]
    assert not layout.client_file.exists()


def test_leave_in_a_hub_home_is_refused_and_touches_no_file() -> None:
    layout = client_layout()
    store = make_local_store(layout, "hub-data")
    layout.hub_file.write_text("bind: x\n", encoding="utf-8")
    # Files a missing store leaves beside it must stay: they may hold the hub's rows.
    wal = Path(f"{store}-wal")
    store.unlink()
    wal.write_bytes(b"rows the hub may need")
    before = files_of(layout.state_home)

    with pytest.raises(JoinError, match="hub.yaml"):
        leave()

    assert files_of(layout.state_home) == before
    assert wal.read_bytes() == b"rows the hub may need"


def test_leave_in_a_home_that_is_not_joined_exits_0_and_creates_no_file(
    capsys: pytest.CaptureFixture[str],
) -> None:
    layout = client_layout()
    before = files_of(layout.state_home)

    code = main(["leave"])

    assert code == EXIT_OK
    assert "nothing to do" in capsys.readouterr().out
    assert files_of(layout.state_home) == before
    assert leave().removed == []


def test_a_client_file_with_no_certificate_fails_a_call_and_leave_still_works(
    hub: InProcessHub,
) -> None:
    layout = client_layout()
    join(hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False)
    layout.pinned_cert.unlink()

    with pytest.raises(ClientFileError, match="pinned-hub-cert"):
        wiring.invoke(OperationName.DECISIONS, {}, None, Door.CLI)
    report = leave()

    assert report.removed == [layout.client_file]
    assert not layout.client_file.exists()


def test_the_cli_joins_and_leaves(
    hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["join", *join_words(hub), "-j"]) == EXIT_OK
    assert '"machine": "alpha"' in capsys.readouterr().out

    assert main(["leave", "-j"]) == EXIT_OK
    assert '"removed"' in capsys.readouterr().out


def _question_on_beta(hub: InProcessHub) -> None:
    """A question whose run is on ``beta``, seeded in the hub store."""
    with hub.rig.open_store() as store:
        with store.read() as transaction:
            beta = machine_for_token(transaction, hash_token(BETA_TOKEN))
        assert beta is not None
        store.act_as(beta)
        with store.write() as transaction:
            insert_question(transaction, waiting_question(member_id=CORE), now=NOW)


def test_a_joined_machine_serves_the_served_operations_through_the_hub_and_no_other(
    hub: InProcessHub,
) -> None:
    layout = client_layout()
    join(hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False)
    _question_on_beta(hub)
    before = files_of(layout.state_home)

    listed = wiring.invoke(OperationName.DECISIONS, {}, None, Door.CLI)
    answered = wiring.invoke(
        OperationName.ANSWER,
        {"run_id": KEY.run_id, "text": "300 lines"},
        Path("/anywhere"),
        Door.CLI,
    )
    with pytest.raises(ValueError, match="handle_pause is not run in-process"):
        wiring.invoke(OperationName.HANDLE_PAUSE, {}, Path("/anywhere"), Door.CLI)

    assert getattr(listed, "outcome").value == "listed"  # noqa: B009
    assert isinstance(answered, AnswerResult)
    assert answered.outcome is AnswerOutcome.RECORDED
    assert answered.resume is None
    assert answered.waiting_on_machine is not None
    assert answered.waiting_on_machine.machine == "beta"
    assert hub.rig.rows("SELECT via FROM answers") == [("cli",)]
    # The after-step's file clean-up writes its marker; nothing else is local.
    assert [f for f in files_of(layout.state_home) if f != PRUNE_MARKER_NAME] == before
    assert not layout.store_path.exists()
