"""``subprocess.run`` for commands that are not worth waiting for once something else is
decided (slice 325, D5): each ends when it is told to, and none starts after that.
"""

from __future__ import annotations

import subprocess
import threading
import time
from collections.abc import Sequence
from typing import Any, Final

from amoeba.upstream.context_forge.cli_call import CfRun

#: How often a command that runs is looked at.
_STOP_CHECK_SECONDS: Final = 0.05


def run_until(stopped: threading.Event) -> CfRun:
    """A stand-in for ``subprocess.run`` as ``run_cf`` and ``list_runs`` call it: with a
    time limit, both outputs captured and no input. A command that ``stopped`` ends
    fails as one whose time is over."""

    def run(
        argv: Sequence[str],
        *,
        timeout: float,
        capture_output: bool,
        check: bool,
        **given: Any,
    ) -> subprocess.CompletedProcess[str]:
        if not capture_output or check:
            raise ValueError("the outputs are captured, and the caller checks the exit")
        ends = time.monotonic() + timeout
        if stopped.is_set():
            raise subprocess.TimeoutExpired(argv, 0)
        # The same fixed commands as ``subprocess.run`` would be given.
        with subprocess.Popen(
            argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **given
        ) as process:
            try:
                out, err = _output_of(process, stopped, ends)
            except BaseException:
                process.kill()  # leaving the block waits for its end
                raise
        return subprocess.CompletedProcess(argv, process.returncode, out, err)

    return run


def _output_of(
    process: subprocess.Popen[str], stopped: threading.Event, ends: float
) -> tuple[str, str]:
    """What the command printed, once it has ended.

    Raises:
        subprocess.TimeoutExpired: It was stopped, or its time is over.
    """
    while True:
        left = ends - time.monotonic()
        # Asked again, ``communicate`` goes on where it was.
        try:
            return process.communicate(timeout=min(max(left, 0), _STOP_CHECK_SECONDS))
        except subprocess.TimeoutExpired:
            if stopped.is_set() or left <= 0:
                raise
