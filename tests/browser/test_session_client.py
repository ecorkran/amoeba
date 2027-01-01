"""``session_client.py`` as the client of a session whose hooks run (slice 324): what
the session reports, what it hears, and that nothing outlives it. No browser is needed;
it is here with the agents the browser tests start."""

from __future__ import annotations

import sqlite3
import subprocess
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from typing import Any, Final

import pytest
from hub_fixture import amoeba_script
from process_containment import contained_popen, pids_naming
from session_turns import KEPT_IN, Session

from browser.agent_support import (
    COMMAND_SECONDS,
    SoloMachine,
    agent,
    asking,
    solo_machine,
)
from browser.session_client import Mode

QUESTION: Final = "Teal or amber?"
#: Its first tick and both hooks, on a loaded machine.
BEGINS_SECONDS: Final = 60.0
#: How long a process may take to end once what started it is gone.
ENDS_SECONDS: Final = 10.0
REPORTS: Final = (
    "SELECT state, line, conversation_id FROM session_reports ORDER BY report_id"
)


@pytest.fixture
def solo(tmp_path: Path) -> SoloMachine:
    return solo_machine(tmp_path / "solo")


def _stored(solo: SoloMachine, query: str) -> list[tuple[Any, ...]]:
    path = Path(solo.environment["AMOEBA_HOME"]) / "amoeba.sqlite3"
    with closing(sqlite3.connect(path, timeout=10)) as raw:
        return raw.execute(query).fetchall()


def _amoeba(solo: SoloMachine, *arguments: str) -> str:
    child = contained_popen(
        [amoeba_script(), *arguments],
        cwd=solo.checkout,
        env=solo.environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    out, _ = child.communicate(timeout=COMMAND_SECONDS)
    assert child.returncode == 0, out
    return out


def _listing() -> str:
    return subprocess.run(
        ["ps", "-axo", "pid=,ppid=,etime=,command="],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def _wait_for(happened: Callable[[], bool], what: str, seconds: float) -> None:
    until = time.monotonic() + seconds
    while not happened():
        assert time.monotonic() < until, f"never: {what}"
        time.sleep(0.1)


def _commands(pids: set[int]) -> list[str]:
    """What those of ``pids`` that still run are."""
    lines = [line.split(maxsplit=3) for line in _listing().splitlines()]
    return [line[3] for line in lines if len(line) == 4 and int(line[0]) in pids]


def test_its_report_names_the_conversation_and_it_is_told_of_an_answer(
    solo: SoloMachine,
) -> None:
    conversation = Session("one", solo.checkout / KEPT_IN).id
    begins = asking(QUESTION, "Use teal.")
    with agent(solo.environment, solo.checkout, "one", Mode.READ, *begins) as one:
        _wait_for(lambda: bool(_stored(solo, REPORTS)), "a report", BEGINS_SECONDS)

        assert _stored(solo, REPORTS) == [("waiting", QUESTION, conversation)]
        _amoeba(solo, "answer", "case:1", "--text", "Teal.")
        one.wait_until_printed("one notice case:1:answered answered")
        # It reads its inbox again, with the notice still there.
        time.sleep(5)

    assert len([line for line in one.lines if "notice" in line]) == 1


@pytest.mark.parametrize("hook", ["record-said", f"{KEPT_IN}/bin/claude"])
def test_stopped_during_a_hook_it_ends_and_leaves_no_process(
    solo: SoloMachine, tmp_path: Path, hook: str
) -> None:
    # The user's words name this test's directory, so its processes are found by it.
    says = ("--say", f"Look in {tmp_path}.")
    ends = ("--end", QUESTION, "--reply", "hang")
    with agent(solo.environment, solo.checkout, "one", Mode.READ, *says, *ends) as one:
        pids: set[int] = set()

        def runs() -> bool:
            pids.update(pids_naming(_listing(), [str(tmp_path)]))
            return any(hook in command for command in _commands(pids))

        _wait_for(runs, hook, BEGINS_SECONDS)
        # Its client, its server, the hook and what the hook started.
        assert len(_commands(pids)) >= 3

        one.stop()

    _wait_for(lambda: not _commands(pids), "all have ended", ENDS_SECONDS)
    assert not pids_naming(_listing(), [str(tmp_path)])
