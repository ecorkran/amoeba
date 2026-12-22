"""``amoeba view`` with no hub: the page served from the local store on loopback, as a
real process (slice 380, 8.3; Success Criteria)."""

from __future__ import annotations

import http.client
import json
import os
import re
import signal
import socket
import sqlite3
import subprocess
import threading
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest
from live_environment import process_environment
from process_containment import contained_popen

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.view_local import _bind  # pyright: ignore[reportPrivateUsage]
from amoeba.config.home import state_layout
from amoeba.hub.view_sign_in import cookie_name
from cli.cli_support import AMOEBA, SYSTEM_PATH, run_amoeba, write_config

LINK = re.compile(r"^open: +http://127\.0\.0\.1:(\d+)/view/#code=(\S+)$", re.MULTILINE)
WAIT_SECONDS = 30.0
MACHINES = {"subject": "machines"}
SESSIONS = {"subject": "sessions"}


def _start(tmp_path: Path) -> subprocess.Popen[str]:
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    environment = process_environment(
        os.environ,
        PATH=f"{tmp_path / 'bin'}{os.pathsep}{SYSTEM_PATH}",
        HOME=str(home),
        AMOEBA_HOME=os.environ["AMOEBA_HOME"],
    )
    return contained_popen(
        [str(AMOEBA), "view", "--no-open"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=environment,
        cwd=tmp_path,
    )


def _first_lines(child: subprocess.Popen[str]) -> list[str]:
    """The lines the command prints before it serves: the link and the note."""
    lines: list[str] = []
    done = threading.Event()

    def collect() -> None:
        assert child.stdout is not None
        for line in child.stdout:
            lines.append(line.rstrip("\n"))
            if len(lines) == 2:
                done.set()
                return

    threading.Thread(target=collect, daemon=True).start()
    assert done.wait(WAIT_SECONDS), (lines, child.poll())
    return lines


def _post(
    port: int, path: str, body: object, cookie: str | None
) -> tuple[int, dict[str, str], dict[str, Any]]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    host = f"127.0.0.1:{port}"
    headers = {"Origin": f"http://{host}"}
    if cookie is not None:
        headers["Cookie"] = f"{cookie_name(host, 'http')}={cookie}"
    try:
        connection.request("POST", path, json.dumps(body).encode(), headers)
        response = connection.getresponse()
        sent = {key.lower(): value for key, value in response.getheaders()}
        return response.status, sent, json.loads(response.read())
    finally:
        connection.close()


def _view_rows(store: Path) -> str:
    """Every row of the two view tables as text, to look for a secret in."""
    with closing(sqlite3.connect(store)) as raw:
        return str(
            [
                raw.execute(f"SELECT * FROM {table}").fetchall()  # noqa: S608 - fixed names
                for table in ("view_codes", "view_sign_ins")
            ]
        )


def _read(port: int, cookie: str, document: object) -> tuple[int, dict[str, Any]]:
    status, _, reply = _post(port, "/view/call/list", {"document": document}, cookie)
    return status, reply


def test_the_socket_accepts_connections_before_the_server_starts() -> None:
    # The link is printed before uvicorn starts; a browser that connects in between
    # waits in the backlog, which a bound socket that is not listening would refuse.
    with closing(_bind(None)) as listener:
        port = listener.getsockname()[1]
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            pass


def test_the_link_signs_in_both_reads_answer_sign_out_ends_it_and_ctrl_c_stops(
    tmp_path: Path,
) -> None:
    write_config()
    child = _start(tmp_path)
    try:
        lines = _first_lines(child)
        link = LINK.match(lines[0])
        assert link is not None, lines
        port, code = int(link.group(1)), link.group(2)
        assert "this machine's own store" in lines[1]

        status, headers, _ = _post(port, "/view/sign-in", {"code": code}, None)
        assert status == 200
        assert "secure" not in headers["set-cookie"].lower()
        cookie = headers["set-cookie"].split(";")[0].split("=", 1)[1]

        machines_status, machines = _read(port, cookie, MACHINES)
        sessions_status, sessions = _read(port, cookie, SESSIONS)
        assert machines_status == sessions_status == 200
        assert [row["name"] for row in machines["result"]["machines"]] == ["local"]
        assert sessions["result"]["sessions"] == []

        rows = _view_rows(state_layout().store_path)
        assert rows and code not in rows and cookie not in rows

        ended = run_amoeba(tmp_path, "view", "--sign-out-all")
        assert ended.returncode == EXIT_OK, ended.stderr
        assert ended.stdout.strip() == "1"
        status_after, signed_out = _read(port, cookie, MACHINES)
        assert status_after == 401
        assert signed_out["code"] == "signed_out"

        child.send_signal(signal.SIGINT)
        assert child.wait(timeout=WAIT_SECONDS) == EXIT_OK
    finally:
        if child.poll() is None:
            child.kill()
        child.communicate()
    with (
        pytest.raises(ConnectionRefusedError),
        socket.create_connection(("127.0.0.1", port), timeout=2),
    ):
        pass
