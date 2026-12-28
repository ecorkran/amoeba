"""``stand_in_turn.py``, which the walkthrough of slice 320 runs its turns with."""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from cli.cli_support import write_config
from cli.stand_in_support import cases, give_standing_answer, reason_in
from live_environment import process_environment
from stand_in_turn import KEPT_IN, Session
from transcript_entries import pm_prompt

from amoeba.store.case_values import CaseReason, CaseState

SCRIPT = Path(__file__).parent / "stand_in_turn.py"
RULE = "Always review before you commit."
#: Well past what the script takes, so that one that hangs fails the test.
LIMIT_SECONDS = 60


def _turn(directory: Path, *arguments: str) -> list[str]:
    """What the script printed, by line."""
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *arguments],
        cwd=directory,
        env=process_environment(os.environ, AMOEBA_HOME=os.environ["AMOEBA_HOME"]),
        capture_output=True,
        text=True,
        timeout=LIMIT_SECONDS,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout.splitlines()


def test_a_settled_turn_and_then_a_declined_one(tmp_path: Path) -> None:
    write_config()
    number = give_standing_answer(RULE)

    assert _turn(tmp_path, "say", "one", "Design slice 9.") == ["exit 0"]
    settled = _turn(
        tmp_path,
        *("end", "one", "Want me to run the review?"),
        *("--reply", "settled", "--standing", str(number)),
    )

    assert settled[1:] == ["exit 0", "model asked: 1"]
    reason = reason_in(settled[0].removeprefix("stdout: "))
    assert RULE in reason
    assert "This is case 1" in reason
    [case] = cases()
    assert case.status.state is CaseState.SETTLED

    declined = _turn(tmp_path, "end", "one", "I did not run it. Do you want it?")

    assert declined == ["exit 0", "model asked: 0"]
    [case] = cases()
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.DECLINED,
    )


def test_a_hung_reply_that_is_killed_leaves_no_process(tmp_path: Path) -> None:
    write_config()
    kept = tmp_path / KEPT_IN
    kept.mkdir()
    Session("two", kept).add(pm_prompt("Design slice 10.", "p1", datetime.now(UTC)))

    killed = _turn(
        tmp_path,
        *("end", "two", "Which port?", "--reply", "hang", "--kill-after", "5"),
    )

    assert killed == ["exit -9", "model asked: 1"]
    listed = subprocess.run(
        ["ps", "-axo", "command"], capture_output=True, text=True, check=True
    )
    # The fixture `claude` is run by its path, which is below this test's directory.
    assert str(kept / "bin") not in listed.stdout
    [case] = cases()
    assert case.status.state is CaseState.JUDGING


def test_it_refuses_to_run_without_a_named_home(tmp_path: Path) -> None:
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "say", "one", "Hello."],
        cwd=tmp_path,
        env=process_environment(os.environ),
        capture_output=True,
        text=True,
        timeout=LIMIT_SECONDS,
        check=False,
    )

    assert done.returncode == 1
    assert "AMOEBA_HOME" in done.stderr
    assert not (tmp_path / KEPT_IN).exists()
