"""The client a process was started by (slice 381, D2).

``amoeba-mcp`` and a hook are both started by the same client, sometimes with a shell
or ``uv`` between. Each goes up from its own parent and takes the first process that is
not one of those, so both arrive at the same number, which ties the hook's report to
the server's session. Only the nearest counts: a ``claude -p`` started from a session's
shell has the outer ``claude`` above it too, and must not report for it.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final

from amoeba.operations.errors import stderr_text

#: Programs that only start others. Linux cuts a name to 15 characters, more than any
#: of these.
STARTER_PROGRAMS: Final = frozenset({"sh", "bash", "dash", "zsh", "fish", "uv"})
#: One read of every process takes about 0.05 seconds.
PS_TIMEOUT_SECONDS: Final = 2
PS_COMMAND: Final = ("ps", "-axo", "pid=,ppid=,comm=")
#: The process every other one descends from; the walk ends there.
_FIRST_PID: Final = 1

#: ``subprocess.run`` in production, a fake in tests.
type PsRunner = Callable[..., subprocess.CompletedProcess[str]]


@dataclass(frozen=True)
class ClientProcessMissing:
    """No client was found, and why."""

    reason: str


def parse_ps(text: str) -> dict[int, tuple[int, str]]:
    """Each process id with its parent's and its program's name: the last part of a
    path, without the ``-`` of a login shell. A line that does not parse is skipped."""
    table: dict[int, tuple[int, str]] = {}
    for line in text.splitlines():
        parts = line.split(maxsplit=2)
        if len(parts) != 3 or not (parts[0].isdecimal() and parts[1].isdecimal()):
            continue
        name = PurePosixPath(parts[2].strip()).name.removeprefix("-")
        table[int(parts[0])] = (int(parts[1]), name)
    return table


def nearest_client(table: dict[int, tuple[int, str]], start_pid: int) -> int | None:
    """The first process above ``start_pid`` that is not a starter program, or
    ``None`` when the walk leaves the table or reaches the first process."""
    seen = {start_pid}
    pid = start_pid
    while pid in table:
        pid = table[pid][0]
        # A table read while processes end could hold a loop; it must not hang a hook.
        if pid <= _FIRST_PID or pid in seen or pid not in table:
            return None
        if table[pid][1] not in STARTER_PROGRAMS:
            return pid
        seen.add(pid)
    return None


def find_client_process(
    runner: PsRunner = subprocess.run,
) -> int | ClientProcessMissing:
    """The process id of the client this process was started by."""
    try:
        completed = runner(
            list(PS_COMMAND),
            capture_output=True,
            text=True,
            errors="replace",
            timeout=PS_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        # Expected external failures (no `ps`, too slow): an answer, not a bug.
        return ClientProcessMissing(f"ps failed: {stderr_text(error)}")
    if completed.returncode != 0:
        return ClientProcessMissing(f"ps exited {completed.returncode}")
    client = nearest_client(parse_ps(completed.stdout), os.getpid())
    if client is None:
        return ClientProcessMissing("no client was found above this process")
    return client
