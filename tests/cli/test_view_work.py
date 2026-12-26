"""``amoeba view`` with no hub does its machine's work while it serves (383 D8)."""

from __future__ import annotations

import json
import logging
import os
import re
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from live_environment import process_environment
from operations.pause_support import FakeChild, SpawnRecorder
from process_containment import contained_popen, stop_processes_naming
from report_hold import hold_off_reports, let_reports_be_due
from store.question_support import KEY, seed_members, waiting_question
from user_configs import example_config_text

from amoeba import wiring
from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.view_work import THREAD_NAME, LocalWork
from amoeba.config.home import state_layout
from amoeba.config.user_config import ConfigError
from amoeba.hub.view_calls import PageEdges, handle_page_call
from amoeba.hub.view_sign_in import HTTP, ViewPost, cookie_name
from amoeba.operations.deps import Deps
from amoeba.operations.local_store import open_state_store, open_state_store_for_reading
from amoeba.operations.resume_run import RESUME_RUN_COMMAND
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND
from amoeba.store.machines import hash_token, the_owner
from amoeba.store.questions import insert_question
from amoeba.store.view_sign_ins import insert_sign_in, new_secret
from amoeba.wire.protocol import DoneReply, parse_reply
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring import load_config
from cli.cli_support import SYSTEM_PATH, write_config
from cli.test_view_local import LINK, first_lines, post

HOST = "127.0.0.1:9000"
SCRIPT = Path("/installed/bin/amoeba")
POLL_SECONDS = 0.1
WAIT_SECONDS = 30.0
ANSWER = {"run_id": KEY.run_id, "paused_at": KEY.paused_at, "text": "300 lines"}

#: The real command with a stand-in for the ``amoeba`` script it starts children from.
VIEW_WITH_A_STUB = """
import sys
from dataclasses import replace
from pathlib import Path
from amoeba.cli import view_local
from amoeba.cli.main import main
real = view_local.default_deps
stub = Path(sys.argv[1])
view_local.default_deps = lambda layout: replace(
    real(layout), amoeba_script=lambda: stub
)
sys.exit(main(["view", "--no-open"]))
"""
#: A child that says it started, says so if a signal reaches it, and ends by itself.
SLEEPER = """#!/bin/sh
trap 'echo signalled >> "$0.log"' INT TERM HUP
echo "$$ $1" >> "$0.log"
for _ in $(seq 300); do sleep 0.2; done
"""


def _eventually(what: Callable[[], bool]) -> None:
    deadline = time.monotonic() + WAIT_SECONDS
    while not what():
        assert time.monotonic() < deadline, "it did not happen in time"
        time.sleep(0.01)


@dataclass
class Home:
    """This machine's home, with a question that waits on the PM and a recorder in
    place of what starts children."""

    spawner: SpawnRecorder
    #: How many passes of the after-step have begun.
    passes: int = 0

    def deps(self) -> Deps:
        self.passes += 1
        real = wiring.default_deps(state_layout())
        return replace(real, spawn=self.spawner, amoeba_script=lambda: SCRIPT)

    def work(self) -> LocalWork:
        return LocalWork(state_layout(), self.deps, POLL_SECONDS)

    def commands(self) -> list[str]:
        return [call.argv[1] for call in self.spawner.calls]


@pytest.fixture
def home() -> Iterator[Home]:
    write_config()
    with open_state_store(state_layout()) as store:
        seed_members(store)
        hold_off_reports(store)
        with store.write() as transaction:
            new = waiting_question()
            assert insert_question(transaction, new, now=datetime.now(UTC))
    yield Home(SpawnRecorder([FakeChild(None), FakeChild(None)]))


def _answer_on_the_page() -> None:
    layout, cookie = state_layout(), new_secret()
    with open_state_store(layout) as store, store.write() as transaction:
        owner = the_owner(transaction)
        now = datetime.now(UTC)
        insert_sign_in(transaction, hash_token(cookie), owner, now, 1)
    edges = PageEdges(
        scheme=HTTP,
        open_read_store=lambda: open_state_store_for_reading(layout),
        open_write_store=lambda: open_state_store(layout),
        clock=lambda: datetime.now(UTC),
        load_config=load_config,
        door_version=DOOR_VERSION,
    )
    headers = {
        "Origin": f"{HTTP}://{HOST}",
        "Host": HOST,
        "Cookie": f"{cookie_name(HOST, HTTP)}={cookie}",
    }
    body = json.dumps({"document": ANSWER}).encode()
    reply = handle_page_call("answer", ViewPost(headers, body, "peer"), edges)
    assert isinstance(parse_reply(reply.body), DoneReply), reply


def test_an_answer_on_the_page_starts_its_resume_within_two_polls(home: Home) -> None:
    with home.work():
        _eventually(lambda: home.passes > 0)
        assert home.spawner.calls == []
        _answer_on_the_page()
        answered_at = home.passes
        _eventually(lambda: home.spawner.calls != [])
        assert home.passes <= answered_at + 2

    assert home.commands() == [RESUME_RUN_COMMAND]
    assert THREAD_NAME not in {thread.name for thread in threading.enumerate()}


def test_a_due_report_is_started_once(home: Home) -> None:
    with open_state_store(state_layout()) as store:
        let_reports_be_due(store)

    with home.work():
        _eventually(lambda: home.passes > 2)

    assert home.commands() == [REPORT_MACHINE_COMMAND]


def test_a_pass_that_fails_is_one_line_and_the_next_one_works(
    home: Home, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING)
    failing = threading.Event()
    failing.set()
    failures: list[int] = []

    def deps() -> Deps:
        if failing.is_set():
            failures.append(1)
            raise ConfigError("config.yaml: broken")
        return home.deps()

    with LocalWork(state_layout(), deps, POLL_SECONDS):
        _eventually(lambda: len(failures) > 2)
        _answer_on_the_page()
        failing.clear()
        _eventually(lambda: home.spawner.calls != [])

    said = [r for r in caplog.records if "after-step failed" in r.getMessage()]
    assert len(said) == 1


def _start_view(tmp_path: Path, stub: Path) -> subprocess.Popen[str]:
    """The command in a process group of its own, as a terminal starts it."""
    return contained_popen(
        [sys.executable, "-c", VIEW_WITH_A_STUB, str(stub)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
        env=process_environment(
            os.environ,
            PATH=SYSTEM_PATH,
            HOME=str(tmp_path),
            AMOEBA_HOME=os.environ["AMOEBA_HOME"],
        ),
        cwd=tmp_path,
    )


def _is_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


@pytest.mark.usefixtures("home")
def test_ctrl_c_ends_the_page_and_leaves_the_resumed_run_going(tmp_path: Path) -> None:
    polls = f"notify_poll_seconds: {POLL_SECONDS}"
    write_config(re.sub(r"(?m)^notify_poll_seconds:.*$", polls, example_config_text()))
    stub = tmp_path / "amoeba-stub"
    stub.write_text(SLEEPER, encoding="utf-8")
    stub.chmod(0o755)
    log = Path(f"{stub}.log")
    child = _start_view(tmp_path, stub)
    try:
        link = LINK.match(first_lines(child)[0])
        assert link is not None
        port, code = int(link.group(1)), link.group(2)
        _, headers, _ = post(port, "/view/sign-in", {"code": code}, None)
        cookie = headers["set-cookie"].split(";")[0].split("=", 1)[1]
        status, _, reply = post(port, "/view/call/answer", {"document": ANSWER}, cookie)
        assert status == 200, reply
        assert reply["result"]["result"]["waiting_on_machine"]["machine"] == "local"
        _eventually(lambda: log.exists() and log.read_text().endswith("\n"))
        pid, command = log.read_text().split()
        assert command == RESUME_RUN_COMMAND

        # What a terminal sends for Ctrl-C: the signal to the whole foreground group.
        os.killpg(child.pid, signal.SIGINT)

        assert child.wait(timeout=WAIT_SECONDS) == EXIT_OK
        assert child.stderr is not None and child.stderr.read() == ""
        assert _is_running(int(pid))
        assert log.read_text().split() == [pid, command]
    finally:
        if child.poll() is None:
            child.kill()
        child.communicate()
        stop_processes_naming([str(stub)])
    _eventually(lambda: not _is_running(int(pid)))
