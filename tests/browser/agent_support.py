"""Stand-ins for agents for the page's browser tests (slice 386): ``session_client.py``
started in a checkout, and a machine with no hub that has one."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, Final

from hub_clients import BIN_DIRECTORY, clone_repo, install_client_tools
from hub_fixture import amoeba_script
from hub_mcp import SERVER
from process_containment import contained_popen

from amoeba.store.case_values import CaseNeeds
from browser.page_support import no_hub_home
from browser.session_client import Mode

CLIENT_SCRIPT: Final = Path(__file__).with_name("session_client.py")
#: The program and the member a machine with no hub has here.
PROGRAM: Final = "solo"
MEMBER: Final = "write-fixture"
#: Its turn in hand, its server's exit call and the interpreter's end.
STOP_SECONDS: Final = 30.0
#: Longer than its server's start, its first tick and one turn, on a loaded machine.
TURN_SECONDS: Final = 60.0
COMMAND_SECONDS: Final = 60.0


@dataclass
class Agent:
    """A running ``session_client.py`` and what it has printed."""

    name: str
    process: subprocess.Popen[str]
    lines: list[str] = field(default_factory=lambda: list[str]())
    problems: list[str] = field(default_factory=lambda: list[str]())

    @property
    def asks(self) -> str:
        """The line it waits with, which its card shows."""
        return f"{self.name}: now or Friday?"

    def wait_until_got(self, message_id: str, text: str) -> None:
        self.wait_until_printed(f"{self.name} got {message_id} {text}")

    def wait_until_printed(self, line: str) -> None:
        self._wait(lambda: line in self.lines)

    def stop(self) -> None:
        """Ask it to end, and wait: its server has then made its exit call."""
        self.process.send_signal(signal.SIGTERM)
        assert self.process.wait(timeout=STOP_SECONDS) == 0, self.problems

    def _wait(self, happened: Callable[[], bool]) -> None:
        deadline = time.monotonic() + TURN_SECONDS
        while not happened():
            told = f"{self.name} printed {self.lines}, and on stderr {self.problems}"
            assert time.monotonic() < deadline, told
            time.sleep(0.1)


def asking(question: str, recommends: str) -> tuple[str, ...]:
    """The options for ``agent``: the user gave it work, and it ends its turn with
    ``question``, which is theirs to decide."""
    return (
        *("--say", "Design slice 10.", "--end", question),
        *("--reply", "for_pm", "--needs", CaseNeeds.DECISION),
        *("--question", question, "--recommend", recommends),
    )


def _keep(stream: IO[str], lines: list[str]) -> None:
    lines.extend(line.rstrip("\n") for line in stream)


@contextmanager
def agent(
    environment: Mapping[str, str],
    directory: Path,
    name: str,
    mode: Mode,
    *options: str,
) -> Generator[Agent]:
    """``name`` in ``directory``, stopped at the close if a test has not stopped it.
    ``options`` are those of ``session_client.py`` for the turn it begins with."""
    child = contained_popen(
        [sys.executable, str(CLIENT_SCRIPT), str(SERVER), name, mode.value, *options],
        cwd=directory,
        env=dict(environment),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    running = Agent(name, child)
    assert child.stdout is not None and child.stderr is not None
    readers = [
        threading.Thread(target=_keep, args=(stream, lines), daemon=True)
        for stream, lines in (
            (child.stdout, running.lines),
            (child.stderr, running.problems),
        )
    ]
    for reader in readers:
        reader.start()
    try:
        yield running
        if child.poll() is None:
            running.stop()
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        for reader in readers:
            reader.join(timeout=STOP_SECONDS)


@dataclass(frozen=True)
class SoloMachine:
    """A machine with no hub, and the checkout of its one member."""

    environment: dict[str, str]
    checkout: Path


def solo_machine(home: Path) -> SoloMachine:
    """A throwaway home with no hub and one member, its ``cf`` and ``sq`` stubs."""
    environment = no_hub_home(home)
    install_client_tools(home)
    environment["PATH"] = os.pathsep.join(
        [str(home / BIN_DIRECTORY), environment["PATH"]]
    )
    checkout = clone_repo(home, MEMBER, None, "solo-project")
    child = contained_popen(
        [amoeba_script(), "add", "--program", PROGRAM],
        cwd=checkout,
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    out, _ = child.communicate(timeout=COMMAND_SECONDS)
    assert child.returncode == 0, out
    return SoloMachine(environment, checkout)
