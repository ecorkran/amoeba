"""``amoeba stand-in``: the Claude Code ``Stop`` hook's command line.

Claude Code runs it at the end of every agent turn, with the hook's JSON on stdin. When
the closing message hands the user something their rules settle, it prints a ``block``
decision whose reason is the stand-in's instruction, and the agent keeps working: the
stand-in's answer counts as the user's. Otherwise it prints nothing and the turn ends.
A turn can be sent back more than once, up to ``MAX_DECISIONS_PER_TURN``, and only when
the agent worked since the last decision (``operations.turn_decisions``).
Every judgement is a line in
``<logs>/stand-in/<day>.jsonl``.

A failure (no model, a timeout, an unreadable reply)
is one line on stderr and exit 1, which Claude Code shows without stopping the session;
the turn ends as it would have.

It also reports what the session is doing once the turn's end is judged (381, D5), with
the child ``report-turn`` starts. That report never changes what is printed or the exit
code.
CLI-only: no ``OperationName``, no tool, no ``-j``.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import replace
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from typing import Any, Final

from amoeba.cli.day_log import append_day_line
from amoeba.cli.help_format import add_command
from amoeba.cli.stand_in_input import StandInError, closing_message, transcript_path
from amoeba.cli.stand_in_report import TurnEnd, report_turn_end
from amoeba.cli.stand_in_rules import gather_memory, gather_rules
from amoeba.cli.stand_in_said import choose_quote, gather_said
from amoeba.config.home import AmoebaHomeError
from amoeba.operations.client_process import (
    PsRunner,
    find_client_process,
)
from amoeba.operations.list_registry import StandingRow, StandingView
from amoeba.operations.list_view import DefaultListView
from amoeba.operations.names import OperationName
from amoeba.operations.pm_requests import (
    agent_words_before_last_request,
    recent_pm_requests,
    transcript_newest_first,
)
from amoeba.operations.processes import Spawner, start_child
from amoeba.operations.stand_in import (
    CHILD_ENV_VAR,
    PM_REQUESTS_SHOWN,
    Judgement,
    StandingAnswer,
    Verdict,
    VerdictError,
    build_prompt,
    hands_off,
    reason_for,
    standing_lines,
    standing_quote,
)
from amoeba.operations.stand_in_reply import ModelReply, failure_words, read_reply
from amoeba.operations.status_models import HereEntry, StatusResult
from amoeba.operations.turn_decisions import TurnStanding, turn_decisions
from amoeba.store.vocabulary import Door, StandingReach
from amoeba.wire.times import TICK_TIMES
from amoeba.wiring import OPERATIONAL_ERRORS, invoke
from amoeba.wiring_results import is_rejected

logger = logging.getLogger(__name__)

STAND_IN_COMMAND: Final = "stand-in"

#: The model the stand-in asks, and the longest it waits for the reply. The hook's
#: own timeout in settings.json must be above this.
JUDGE_MODEL: Final = "sonnet"
JUDGE_TIMEOUT_SECONDS: Final = 90

#: The day log of judgements.
LOG_DIR_NAME: Final = "stand-in"

EXIT_OK: Final = 0
EXIT_FAILED: Final = 1


def register_stand_in(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        STAND_IN_COMMAND,
        "internal: the end-of-turn hook that settles what agents hand the PM",
        listed=False,
    )
    parser.set_defaults(cli_only=STAND_IN_COMMAND)
    return parser


def _place(cwd: Path) -> HereEntry | None:
    """Which member ``cwd`` is and its programs, or ``None`` when that is not known."""
    try:
        result = invoke(
            OperationName.LIST,
            {},
            cwd,
            Door.CLI,
            after_step=False,
            door_times=TICK_TIMES,
        )
    except AmoebaHomeError:
        raise
    except OPERATIONAL_ERRORS:
        logger.exception("stand-in could not read which member %s is", cwd)
        return None
    if isinstance(result, DefaultListView):
        return result.here
    logger.error("stand-in could not read which member %s is: %s", cwd, result)
    return None


def _reaching(
    rows: tuple[StandingRow, ...], cwd: Path
) -> tuple[StandingRow, ...] | None:
    """The rows that reach ``cwd``'s member, by the rule of ``standing_reaching``
    (``SELECT_STANDING_REACHING``), which a joined machine cannot call. ``None`` when
    a narrower row exists and the place is not known: that row may forbid what one
    that reaches everything allows, so none of them can be used."""
    if all(row.reach is StandingReach.ALL for row in rows):
        return rows
    here = _place(cwd)
    if here is None:
        return None

    def reaches(row: StandingRow) -> bool:
        match row.reach:
            case StandingReach.ALL:
                return True
            case StandingReach.PROGRAM:
                return row.program in here.programs
            case StandingReach.MEMBER:
                # A name is one active member's; a removed member's rows are withdrawn.
                return here.member is not None and row.member_name == here.member

    return tuple(row for row in rows if reaches(row))


def gather_standing(cwd: Path) -> tuple[StandingAnswer, ...] | str:
    """The PM's active standing answers that reach the member ``cwd`` is a checkout
    of, or a line saying why none could be read.

    Read through ``wiring.invoke`` as ``amoeba list standing`` is, so a joined machine
    reads the hub's and any other machine its own store, with one try and no retry
    (``TICK_TIMES``): a hook must not wait on a hub that is down (264 D7).
    """
    try:
        result = invoke(
            OperationName.LIST,
            {"subject": "standing"},
            cwd,
            Door.CLI,
            after_step=False,
            door_times=TICK_TIMES,
        )
    except AmoebaHomeError:
        raise  # no home, no log and no store: fail before the model is asked
    except OPERATIONAL_ERRORS as error:
        logger.exception("stand-in could not read standing answers")
        return f"(the standing answers could not be read: {error})"
    if isinstance(result, StandingView):
        rows = _reaching(result.standing, cwd)
        if rows is None:
            return (
                "(the standing answers could not be read: which member this "
                "directory is, and so which of them apply here, is not known)"
            )
        return tuple(
            StandingAnswer(
                number=row.standing_id,
                reach=row.reach.value,
                given=f"{row.given_at:%Y-%m-%d}",
                text=row.text,
            )
            for row in rows
        )
    # A rejection, or a result of another kind: both are the line, never a raise, so
    # the hook is not cut off from the model by what `list` answered.
    if isinstance(result, StatusResult) and is_rejected(result):
        problems = "; ".join(result.problems)
    else:
        problems = f"list standing gave a {type(result).__name__}"
    logger.error("stand-in could not read standing answers: %s", problems)
    return f"(the standing answers could not be read: {problems})"


def ask_model(prompt: str, model: str, seconds: float) -> ModelReply:
    """One tool-less call to ``model`` in an empty directory, for at most ``seconds``.

    Raises:
        StandInError: The call failed, timed out, or gave no readable verdict.
    """
    environment = {**os.environ, CHILD_ENV_VAR: "1"}
    argv = [
        "claude",
        "-p",
        "--model",
        model,
        "--tools",
        "",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--output-format",
        "json",
    ]
    with tempfile.TemporaryDirectory() as empty:
        try:
            completed = subprocess.run(  # noqa: S603 - fixed argv, prompt on stdin
                argv,
                input=prompt,
                capture_output=True,
                text=True,
                cwd=empty,
                env=environment,
                timeout=seconds,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise StandInError(f"the model call failed: {error}") from error
    if completed.returncode != 0:
        why = failure_words(completed.stdout, completed.stderr)
        raise StandInError(f"the model call exited {completed.returncode}: {why}")
    try:
        return read_reply(completed.stdout)
    except VerdictError as error:
        raise StandInError(str(error)) from error


def judge(hook_input: dict[str, Any]) -> Judgement | None:
    """The judgement for one turn's end, or ``None`` when there is nothing to judge."""
    path = transcript_path(hook_input)
    newest_first = [] if path is None else transcript_newest_first(path)
    earlier = turn_decisions(newest_first)
    continuing = bool(hook_input.get("stop_hook_active"))
    if earlier.standing(continuing=continuing) is not TurnStanding.JUDGE:
        return None  # declined, at the limit, or not countable: the user sees it
    message = closing_message(hook_input)
    if not hands_off(message):
        return None
    requests = recent_pm_requests(newest_first, PM_REQUESTS_SHOWN)
    if not requests:
        return None  # the PM asked this session for nothing: nothing of his to settle
    cwd = Path(str(hook_input.get("cwd") or Path.cwd()))
    standing = gather_standing(cwd)
    answers = () if isinstance(standing, str) else standing
    said = gather_said(hook_input.get("session_id"), newest_first, cwd)
    prompt = build_prompt(
        requests=requests,
        answered=agent_words_before_last_request(newest_first),
        message=message,
        rules=gather_rules(cwd),
        memory=gather_memory(cwd),
        standing=standing if isinstance(standing, str) else standing_lines(answers),
        cwd=str(cwd),
        said_numbers=said.numbers,
        dialogs=said.dialogs,
        decided=earlier.texts,
    )
    judgement = ask_model(prompt, JUDGE_MODEL, JUDGE_TIMEOUT_SECONDS).judgement
    for answer in answers:
        if answer.number == judgement.standing:
            # Quoted by the code, word for word, so the agent can check it (not the
            # model's paraphrase of it).
            judgement = replace(judgement, quotes=standing_quote(answer))
    quote = choose_quote(judgement, said)
    append_day_line(
        LOG_DIR_NAME,
        {
            "cwd": str(cwd),
            "session": hook_input.get("session_id"),
            "verdict": judgement.verdict.value,
            "text": judgement.decision,
            "said": quote.number,
            "request": requests[-1][:2000],
            "message": message[:2000],
        },
        datetime.now(UTC),
    )
    # After the line is written, so the log gets the record's number, not its quote.
    return replace(judgement, quotes=judgement.quotes + quote.text)


#: What ends the judging but not the turn: one stderr line, and exit 1.
_JUDGING_FAILURES: Final = (
    StandInError,
    AmoebaHomeError,
    PackageNotFoundError,  # no install record to choose the default home by
    OSError,
    json.JSONDecodeError,
)


def _failed(error: Exception) -> int:
    """The process boundary: report once, and let the turn end as it would have."""
    sys.stderr.write(f"amoeba stand-in: {error}\n")
    return EXIT_FAILED


def run_stand_in(
    *, spawner: Spawner = start_child, ps_runner: PsRunner = subprocess.run
) -> int:
    """Read the hook's input, judge, report the turn's end, print the decision; the
    process exit code."""
    hook_order = time.monotonic_ns()
    if os.environ.get(CHILD_ENV_VAR):
        return EXIT_OK  # the judge's own session ending: never judged
    try:
        hook_input = json.loads(sys.stdin.read())
    except _JUDGING_FAILURES as error:
        return _failed(error)  # no input, so nothing to report either
    end = TurnEnd(hook_order, find_client_process(ps_runner), spawner)
    judgement: Judgement | None = None
    failure: Exception | None = None
    try:
        judgement = judge(hook_input)
    except _JUDGING_FAILURES as error:
        failure = error
    finally:
        report_turn_end(hook_input, judgement, end)
    if failure is not None:
        return _failed(failure)
    if judgement is None or judgement.verdict is not Verdict.SETTLED:
        return EXIT_OK
    decision = {"decision": "block", "reason": reason_for(judgement.decision, None)}
    sys.stdout.write(json.dumps(decision))
    return EXIT_OK
