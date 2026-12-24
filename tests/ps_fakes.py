"""Fakes of the one ``ps`` that finds the client process (slice 381, D2)."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable
from typing import Final

#: The process id ``fake_ps`` gives the client above this process.
CLIENT_PID: Final = 4242


def ps_printing(
    text: str, returncode: int = 0
) -> Callable[..., subprocess.CompletedProcess[str]]:
    """A runner whose ``ps`` prints ``text``."""

    def run(argv: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(argv, returncode, stdout=text, stderr="")

    return run


def fake_ps(
    client_pid: int = CLIENT_PID,
) -> Callable[..., subprocess.CompletedProcess[str]]:
    """A runner whose ``ps`` shows this process started by a ``claude``."""
    return ps_printing(f"{os.getpid()} {client_pid} python\n{client_pid} 1 claude\n")
