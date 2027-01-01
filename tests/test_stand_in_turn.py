"""``stand_in_turn.py``, which the walkthrough of slice 320 runs its turns with."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from contextlib import suppress
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from cf_fixtures import DEFAULT_WORKTREE, write_fake_cf
from cli.cli_support import write_config
from cli.stand_in_support import cases, give_standing_answer, reason_in
from git_repo import git, make_repo
from live_environment import process_environment
from look_ups.support import Answer, put_on_path
from looking_claude import Script, write_looking_claude
from mcp_server.presence_rig import MEMBER_ID
from session_turns import KEPT_IN, Session
from store.message_support import seed_members
from store.seed import insert_checkout
from transcript_entries import pm_prompt
from turn_end_options import (
    Reads,
    TurnEnd,
    add_carry_options,
    add_end_options,
    carry_script,
)

from amoeba.config.home import state_layout
from amoeba.look_ups.models import LookUpName
from amoeba.operations.check_input import TypedWords
from amoeba.operations.local_store import open_state_store
from amoeba.operations.mandate_orders import OrderRead, StopRead
from amoeba.operations.mandate_outcomes import Reading
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_words import WordsLimits, read_order, read_since
from amoeba.operations.stand_in import CHILD_ENV_VAR, StandInError
from amoeba.operations.stand_in_quotes import look_up_quote
from amoeba.store.case_look_ups import look_ups_of
from amoeba.store.case_values import CaseNeeds, CaseReason, CaseState
from amoeba.store.mandate_values import StepPhase, WorkOrder

SCRIPT = Path(__file__).parent / "stand_in_turn.py"
RULE = "Always review before you commit."
#: Well past what the script takes, so that one that hangs fails the test.
LIMIT_SECONDS = 60
#: How long a process may take to end once what started it is gone.
ENDS_SECONDS = 10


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

    assert settled[1:] == ["exit 0", "model asked: 2"]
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


def test_a_turn_makes_the_look_ups_it_is_told_and_cites_them(tmp_path: Path) -> None:
    write_config()
    kept = tmp_path / KEPT_IN
    kept.mkdir()
    Session("three", kept).add(pm_prompt("Design slice 11.", "p1", datetime.now(UTC)))

    ended = _turn(
        tmp_path,
        *("end", "three", "Which port?", "--reply", "settled"),
        *("--ask", "git_branches", "--ask", 'amoeba_record:{"what": "standing"}'),
    )

    assert ended[1:] == ["exit 0", "model asked: 2"]
    reason = reason_in(ended[0].removeprefix("stdout: "))
    with open_state_store(state_layout()) as store, store.read() as transaction:
        branches, standing = look_ups_of(transaction, 1)
    # No member's repo is here, so the first is unknown and is no basis.
    assert (branches.name, branches.known) == (LookUpName.GIT_BRANCHES, False)
    assert (standing.arguments, standing.known) == ({"what": "standing"}, True)
    assert look_up_quote(standing) in reason
    assert reason.count("This rests on Amoeba's look-up") == 1


@pytest.mark.parametrize("needs", CaseNeeds)
def test_a_question_left_to_him_is_kept_with_what_it_needs(
    tmp_path: Path, needs: CaseNeeds
) -> None:
    _begun(tmp_path, "eight")

    ended = _turn(
        tmp_path,
        *("end", "eight", "Two layouts work. Say the word.", "--reply", "for_pm"),
        *("--needs", needs, "--question", "Which layout?", "--recommend", "Use A."),
    )

    assert ended == ["exit 0", "model asked: 1"]
    [case] = cases()
    assert case.status.reason is CaseReason.LEFT_TO_PM
    assert (case.needs, case.question, case.recommendation) == (
        needs,
        "Which layout?",
        "Use A.",
    )


def _begun(tmp_path: Path, name: str) -> None:
    """A session where the user asked for a slice a moment ago."""
    write_config()
    kept = tmp_path / KEPT_IN
    kept.mkdir()
    Session(name, kept).add(pm_prompt("Design slice 9.", "p1", datetime.now(UTC)))


def test_an_order_is_checked_as_the_script_says(tmp_path: Path) -> None:
    _begun(tmp_path, "six")
    number = give_standing_answer("Always push after a merge.")
    push = (
        *("--reply", "settled", "--text", "Push main."),
        *("--order", f"push:standing {number}:push after a merge"),
    )

    given = _turn(tmp_path, "end", "six", "Merged. Shall I push?", *push)
    stopped = _turn(
        tmp_path,
        *("end", "six", "Merged again. Shall I push?", "--worked", *push),
        *("--stopped", "message 1"),
    )

    assert "Push main. This rests on" in reason_in(given[0].removeprefix("stdout: "))
    assert given[1:] == ["exit 0", "model asked: 2"]
    assert stopped == ["exit 0", "model asked: 2"]
    assert [case.status.reason for case in cases()] == [None, CaseReason.NO_GRANT]


@pytest.mark.parametrize(
    ("check", "printed", "reason"),
    [
        ("unclear", ["exit 0", "model asked: 4"], CaseReason.UNCLEAR),
        ("fail", ["exit 1", "model asked: 2"], CaseReason.CHECK_FAILED),
    ],
)
def test_a_check_that_does_not_get_through_gives_nothing(
    tmp_path: Path, check: str, printed: list[str], reason: CaseReason
) -> None:
    _begun(tmp_path, "seven")

    ended = _turn(
        tmp_path,
        *("end", "seven", "Which port?", "--reply", "settled", "--check", check),
    )

    assert ended[-2:] == printed
    failed = "stderr: amoeba stand-in: the check failed: "
    assert [line.startswith(failed) for line in ended[:-2]] == [True] * (
        check == "fail"
    )
    assert [case.status.reason for case in cases()] == [reason]


def test_what_no_look_up_can_show_is_not_already_done(tmp_path: Path) -> None:
    write_config()
    kept = tmp_path / KEPT_IN
    kept.mkdir()
    Session("five", kept).add(pm_prompt("Design slice 13.", "p1", datetime.now(UTC)))

    ended = _turn(
        tmp_path,
        *("end", "five", "Shall I release it?", "--reply", "already_done"),
        *("--ask", 'amoeba_record:{"what": "standing"}'),
    )

    assert ended == ["exit 0", "model asked: 1"]
    [case] = cases()
    assert (case.status.state, case.decision) == (
        CaseState.FOR_PM,
        "Not shown by a look-up: That version is released.",
    )


def test_a_turn_killed_during_a_look_up_leaves_no_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_config()
    repo = make_repo(tmp_path / "repo")
    git(repo, "remote", "add", "origin", "https://github.com/cli/cli.git")
    with open_state_store(state_layout()) as store, store.write() as transaction:
        seed_members(transaction, MEMBER_ID)
        insert_checkout(
            transaction,
            member_id=MEMBER_ID,
            cf_project_id=MEMBER_ID,
            path=str(repo),
            now=datetime.now(UTC),
        )
    gh = put_on_path(monkeypatch, tmp_path, "gh", Answer(("view",), wait=600))
    write_fake_cf(tmp_path / "programs", DEFAULT_WORKTREE)
    kept = repo / KEPT_IN
    kept.mkdir()
    Session("four", kept).add(pm_prompt("Design slice 12.", "p1", datetime.now(UTC)))

    killed = _turn(
        repo,
        *("end", "four", "Shall I merge it?", "--reply", "settled"),
        # Late enough for `gh` to have begun, and before its 8 seconds are over.
        *("--ask", 'pull_request:{"number": 1}', "--kill-after", "7"),
    )

    assert killed == ["exit -9", "model asked: 1"]
    [call] = gh.calls
    environment = call["env"]
    assert isinstance(environment, dict)
    assert environment[CHILD_ENV_VAR] == "1"  # the server has it too
    for process in (call["pid"], call["parent"]):
        assert isinstance(process, int)
        _assert_ends(process)


def _assert_ends(process: int) -> None:
    """It is gone, or goes within some seconds: the server ends itself once its input
    closes."""
    until = time.monotonic() + ENDS_SECONDS
    while time.monotonic() < until:
        try:
            os.kill(process, 0)
        except ProcessLookupError:
            return
        time.sleep(0.05)
    pytest.fail(f"process {process} is still running")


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


# --- the readings of what the user says about carrying on (slice 325) ----------

WORDS = "Carry on with 100, all designs first, but stop before 102."


def _read_by(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, script: Script
) -> tuple[OrderRead | None, Reading | None]:
    """What each reading gives with the ``claude`` of ``script``; null when it
    failed."""
    programs = write_looking_claude(tmp_path / "bin", tmp_path / "asked", script)
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
    said = [TypedWords(1, datetime.now(UTC), WORDS, None, cut=False)]
    limits = WordsLimits("sonnet", 30, 1)
    parts = MandateParts(initiative=100, order=WorkOrder.SLICES)
    order = since = None
    with suppress(StandInError):  # null, as the docstring says
        order = read_order(100, "Notes", said, limits)
    with suppress(StandInError):  # likewise
        since = read_since(parts, WORDS, None, said, limits)
    return order, since


def _carry_options(*given: str) -> Script:
    parser = argparse.ArgumentParser()
    add_carry_options(parser)
    return carry_script(parser.parse_args(given))


def test_carry_says_what_the_model_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = _carry_options(
        *("--reads-order", "phases", "--reads-through", "tasks", "--reads-last", "104"),
        *("--reads-stop", "stop before 102:102", "--reads-stop", "all designs first"),
        *("--reads-stop", "before 102:102:build"),
    )

    order, _ = _read_by(tmp_path, monkeypatch, script)

    assert order == OrderRead(
        orders_it=True,
        order=WorkOrder.PHASES,
        order_words=WORDS,
        through=StepPhase.TASKS,
        last_slice=104,
        extent_words=WORDS,
        stops=(
            StopRead("stop before 102", 102),
            StopRead("all designs first"),
            StopRead("before 102", 102, StepPhase.BUILD),
        ),
    )


def test_carry_can_find_no_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    order, since = _read_by(tmp_path, monkeypatch, _carry_options("--reads-nothing"))

    assert order == OrderRead(orders_it=False)
    assert since is None


@pytest.mark.parametrize("reads", [None, *Reads])
def test_end_says_how_the_new_words_are_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reads: Reads | None
) -> None:
    parser = argparse.ArgumentParser()
    add_end_options(parser)
    script = TurnEnd.of(
        parser.parse_args([] if reads is None else ["--reads", reads])
    ).script

    assert script.reads_hangs is (reads is Reads.HANG)
    # One that hangs is stopped by whoever asked; here it only fails.
    _, since = _read_by(tmp_path, monkeypatch, replace(script, reads_hangs=False))

    if reads in (None, Reads.FAIL, Reads.HANG):
        assert since is None
    else:
        assert since is not None
        assert since.says == reads
        assert since.words == (None if reads is Reads.NEITHER else WORDS)
