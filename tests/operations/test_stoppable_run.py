"""Commands that end once something else is decided (slice 325, D5)."""

from __future__ import annotations

import subprocess
import sys
import threading
import time
from functools import partial
from pathlib import Path

import pytest

from amoeba.operations.stoppable_run import run_until
from amoeba.upstream.context_forge.cli_call import CfCallFailed, run_cf

SLEEPS = [sys.executable, "-c", "import time; print('on', flush=True); time.sleep(60)"]


def test_a_command_runs_as_subprocess_run_has_it(tmp_path: Path) -> None:
    script = (
        "import os, sys; print('x' * 200_000); print(os.getcwd(), file=sys.stderr); "
        "sys.exit(3)"
    )
    run = partial(run_until(threading.Event()), cwd=tmp_path)

    done = run_cf([sys.executable, "-c", script], run, 30)

    assert isinstance(done, subprocess.CompletedProcess)
    assert (done.returncode, len(done.stdout.strip())) == (3, 200_000)
    assert Path(done.stderr.strip()).resolve() == tmp_path.resolve()


def test_a_command_is_ended_at_its_time_and_when_it_is_stopped() -> None:
    started = time.monotonic()
    late = run_cf(SLEEPS, run_until(threading.Event()), 0.3)
    assert isinstance(late, CfCallFailed)
    assert "timed out" in late.detail

    stopped = threading.Event()
    threading.Timer(0.5, stopped.set).start()
    assert isinstance(run_cf(SLEEPS, run_until(stopped), 60), CfCallFailed)
    assert time.monotonic() - started < 20


def test_no_command_starts_after_that(tmp_path: Path) -> None:
    stopped = threading.Event()
    stopped.set()
    made = tmp_path / "made"

    answer = run_cf(["touch", str(made)], run_until(stopped), 30)

    assert isinstance(answer, CfCallFailed)
    assert not made.exists()


def test_a_command_that_is_not_there_says_so() -> None:
    answer = run_cf(["no-such-program"], run_until(threading.Event()), 1)
    assert isinstance(answer, CfCallFailed)
    assert "could not run" in answer.detail


@pytest.mark.parametrize("wrong", [{"check": True}, {"capture_output": False}])
def test_a_call_of_another_form_is_refused(wrong: dict[str, bool]) -> None:
    form = {"check": False, "capture_output": True, **wrong}
    with pytest.raises(ValueError, match="captured"):
        run_until(threading.Event())(["true"], timeout=1, **form)
