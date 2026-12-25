"""``amoeba view``: usage, exit codes and what is printed (slice 380, 8.3).

A joined machine here talks to a stand-in that answers every call with one reply, or
to no server at all; the real two-machine hub is in ``tests/hub/test_view_joined.py``.
"""

from __future__ import annotations

import json
import socket
from contextlib import closing
from functools import partial
from pathlib import Path

import pytest
from hub.join_relay import FixedJoinServer
from hub.start_support import free_port
from user_configs import example_config_text

from amoeba.cli import view_command
from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_REJECTED, EXIT_USAGE
from amoeba.cli.main import main
from amoeba.cli.parser import build_parser
from amoeba.cli.view_command import PORT_ON_A_JOINED_MACHINE, run_view
from amoeba.client.client_file import ClientFile, write_client_file
from amoeba.config.home import StateLayout, config_path, state_layout
from amoeba.hub.certificate import make_certificate
from amoeba.wire.protocol import HUB_OLDER_MESSAGE, RefusalCode
from amoeba.wire.times import DoorTimes
from amoeba.wiring_door import steps_for
from cli.cli_support import write_config

SHORT = DoorTimes(connect_seconds=1.0, read_seconds=1.0, retry_seconds=0.3)


def _refusal(code: RefusalCode, message: str) -> bytes:
    return json.dumps(
        {"outcome": "refused", "code": code.value, "message": message}
    ).encode()


def _join(layout: StateLayout, address: str, certificate: str) -> None:
    write_client_file(
        layout.client_file, ClientFile(address=address, machine="alpha", token="t")
    )
    layout.pinned_cert.write_text(certificate, encoding="utf-8")


def _run_view(*words: str, opened: list[str] | None = None) -> int:
    """``run_view`` with an injected opener, so no browser is ever started."""
    arguments = build_parser().parse_args(["view", *words])
    sink = [] if opened is None else opened
    return run_view(build_parser(), arguments, sink.append)


def test_sign_out_all_takes_no_other_option(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["view", "--sign-out-all", "--no-open"])
    assert stopped.value.code == EXIT_USAGE
    assert "--sign-out-all takes no other option" in capsys.readouterr().err


def test_port_on_a_joined_machine_is_refused_with_exit_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with FixedJoinServer(b"{}", tmp_path) as server:
        _join(state_layout(), server.address, server.cert_pem)
        assert main(["view", "--port", "9000", "--no-open"]) == EXIT_REJECTED
    assert PORT_ON_A_JOINED_MACHINE in capsys.readouterr().err
    assert server.requests == []


def test_a_hub_older_than_this_machine_says_to_upgrade_the_hub(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    refused = _refusal(RefusalCode.NOT_SERVED, "view_code is not served")
    with FixedJoinServer(refused, tmp_path) as server:
        _join(state_layout(), server.address, server.cert_pem)
        code = main(["view", "--no-open"])
    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert HUB_OLDER_MESSAGE in captured.err
    assert "#code=" not in captured.out


def test_the_hub_down_is_exit_3_with_no_link(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The door's own thirty seconds of retries would only slow the test.
    monkeypatch.setattr(view_command, "steps_for", partial(steps_for, times=SHORT))
    cert, key = tmp_path / "cert.pem", tmp_path / "key.pem"
    make_certificate(cert, key)
    _join(state_layout(), f"127.0.0.1:{free_port()}", cert.read_text())
    code = main(["view", "--no-open"])
    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert "HubUnreachableError" in captured.err
    assert captured.out == ""
    assert "unknown" not in captured.err.lower()


def test_a_certificate_that_is_not_the_pinned_one_is_exit_3_with_no_link(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    other_cert, other_key = tmp_path / "other.pem", tmp_path / "other-key.pem"
    make_certificate(other_cert, other_key)
    with FixedJoinServer(b"{}", tmp_path) as server:
        _join(state_layout(), server.address, other_cert.read_text())
        code = main(["view", "--no-open"])
    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert "HubCertificateError" in captured.err
    assert captured.out == ""


def test_a_taken_port_is_exit_3_naming_it_and_prints_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_config()
    with closing(socket.socket()) as holder:
        holder.bind(("127.0.0.1", 0))
        port = holder.getsockname()[1]
        code = main(["view", "--no-open", "--port", str(port)])
    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert f"127.0.0.1:{port}" in captured.err
    assert captured.out == ""


def test_a_hub_home_is_hub_home_error_with_exit_3(
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_config()
    (config_path().parent / "hub.yaml").write_text("address: x\n", encoding="utf-8")
    code = main(["view", "--no-open"])
    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert "HubHomeError" in captured.err
    assert captured.out == ""


@pytest.mark.parametrize("key", ["view_sign_in_hours", "machine_report_seconds"])
def test_a_config_without_a_key_is_exit_3_naming_it_and_no_link(
    capsys: pytest.CaptureFixture[str], key: str
) -> None:
    kept = [
        line for line in example_config_text().splitlines() if not line.startswith(key)
    ]
    write_config("\n".join(kept) + "\n")
    code = main(["view", "--no-open"])
    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert key in captured.err
    assert "#code=" not in captured.out


def test_a_run_that_fails_opens_no_browser(
    tmp_path: Path,
) -> None:
    refused = _refusal(RefusalCode.NOT_SERVED, "view_code is not served")
    opened: list[str] = []
    with FixedJoinServer(refused, tmp_path) as server:
        _join(state_layout(), server.address, server.cert_pem)
        with pytest.raises(Exception, match="older"):
            _run_view(opened=opened)
    assert opened == []
