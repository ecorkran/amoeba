"""``amoeba stand-in``: the Claude Code ``Stop`` hook's command line.

Claude Code runs it at the end of every agent turn, with the hook's JSON on stdin. When
the closing message hands the user something, the question is recorded as a case on the
hub, a model decides it or leaves it to the user, a second one checks what a decision
orders, and the answer is recorded (slices 320 and 323). Only when the hub has the
decision on record does the hook print it, as a ``block`` whose reason is the stand-in's
instruction, and the agent keeps working. Otherwise it prints nothing and the turn ends.
A turn can be sent back more than once, up to ``MAX_DECISIONS_PER_TURN``, and only when
the agent worked since the last decision (``operations.turn_decisions``).

A failure (no hub, no model, a timeout, an unreadable reply, a check that did not work)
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
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from functools import partial
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from typing import Any, Final

from amoeba.cli.help_format import add_command
from amoeba.cli.stand_in_case import (
    HandOff,
    conversation_of,
    decline_case,
    fail_case,
    model_seconds,
    open_case,
    settle_case,
)
from amoeba.cli.stand_in_input import closing_message, transcript_path
from amoeba.cli.stand_in_look_ups import repos_here, shown_repos, sources_for
from amoeba.cli.stand_in_report import TurnEnd, report_turn_end
from amoeba.cli.stand_in_rules import gather_main_rules, gather_memory, gather_rules
from amoeba.config.home import AmoebaHomeError
from amoeba.operations.check_input import CheckInput, check_input
from amoeba.operations.client_process import PsRunner, find_client_process
from amoeba.operations.errors import ContextForgeError
from amoeba.operations.here import CfRun, gather_caller, git_root
from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.pm_requests import (
    recent_pm_messages,
    transcript_newest_first,
)
from amoeba.operations.processes import Spawner, start_child
from amoeba.operations.stand_in import (
    CHILD_ENV_VAR,
    PM_REQUESTS_SHOWN,
    Judgement,
    StandInError,
    StandingAnswer,
    hands_off,
    reason_for,
)
from amoeba.operations.stand_in_check import ask_plain
from amoeba.operations.stand_in_decide import Models, decide
from amoeba.operations.stand_in_judge import ask_model
from amoeba.operations.stand_in_prompt import ShownRepo
from amoeba.operations.steps.models_cases import (
    CaseSettleOutcome,
    CaseTerms,
    CaseVerdict,
)
from amoeba.operations.turn_decisions import TurnStanding, turn_decisions
from amoeba.store.case_values import CaseReason

STAND_IN_COMMAND: Final = "stand-in"

_NS_PER_SECOND: Final = 1_000_000_000
#: Why an end of the turn that may not be judged goes to the user unjudged.
_UNJUDGED: Final = {
    TurnStanding.TURN_LIMIT: CaseReason.TURN_LIMIT,
    TurnStanding.OTHER_HOOK: CaseReason.OTHER_HOOK,
}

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


@dataclass(frozen=True)
class Decision:
    """A decision on record: only one of these is ever given to an agent (D3)."""

    judgement: Judgement
    case_id: int


def judge(
    hook_input: dict[str, Any], started_ns: int, cf_run: CfRun
) -> Decision | None:
    """The decision for one turn's end, or ``None`` when the turn ends. Each hand-off
    is kept as a case, whether or not a model is asked.

    Raises:
        StandInError: The judge or the check failed, or the case could not be recorded.
    """
    path = transcript_path(hook_input)
    newest_first = [] if path is None else transcript_newest_first(path)
    message = closing_message(hook_input)
    if not hands_off(message):
        return None
    messages = recent_pm_messages(newest_first, PM_REQUESTS_SHOWN)
    if not messages:
        return None  # the PM asked this session for nothing: nothing of his to settle
    earlier = turn_decisions(newest_first)
    standing = earlier.standing(continuing=bool(hook_input.get("stop_hook_active")))
    if standing is TurnStanding.DECLINED:
        if earlier.case_id is not None:  # none: a decision of the release before cases
            decline_case(earlier.case_id, conversation_of(hook_input), message)
        return None
    handed = HandOff(
        conversation=conversation_of(hook_input),
        cwd=str(hook_input.get("cwd") or Path.cwd()),
        message=message,
        messages=messages,
        newest_first=newest_first,
    )
    try:
        here = gather_caller(Path(handed.cwd), cf_run)
        unjudged = _UNJUDGED.get(standing)
    except ContextForgeError:
        # Which standing answers apply is not known, so nothing is judged: the case
        # says so.
        here, unjudged = None, CaseReason.MEMBER_UNKNOWN
    opened = open_case(handed, here, unjudged)
    if opened.terms is None:
        return None
    return _decide(handed, opened.case, opened.terms, started_ns)


def _seconds_since(moment_ns: int) -> float:
    return (time.monotonic_ns() - moment_ns) / _NS_PER_SECOND


def _decide(
    handed: HandOff, case_id: int, terms: CaseTerms, started_ns: int
) -> Decision | None:
    """Judge an open case and settle it; the decision, when it is on record as one. The
    hook started at ``started_ns``, and what is read here is of the judgement's time."""
    opened_ns = time.monotonic_ns()
    answers = tuple(
        StandingAnswer(
            number=answer.number,
            reach=answer.reach.value,
            given=f"{answer.given_at:%Y-%m-%d}",
            text=answer.text,
        )
        for answer in terms.standing
    )
    cwd = Path(handed.cwd)
    try:
        repos = repos_here(terms.repos, cwd)
        known, shown = _read(handed, terms, answers, shown_repos(repos))
        decided = decide(
            known,
            shown,
            Models(judge=terms.model, check=terms.check_model),
            seconds=model_seconds(
                terms.seconds - _seconds_since(opened_ns), _seconds_since(started_ns)
            ),
            max_cost_usd=terms.max_cost_usd,
            ask=partial(
                ask_model,
                sources=sources_for(repos, answers),
                max_cost_usd=terms.max_cost_usd,
            ),
            ask_plain=ask_plain,
        )
    except (StandInError, OSError) as error:
        failed = error if isinstance(error, StandInError) else StandInError(str(error))
        fail_case(case_id, handed.conversation, failed)
        raise
    outcome = settle_case(case_id, handed.conversation, decided)
    if decided.verdict is CaseVerdict.UNCHECKED:
        raise StandInError(f"the check failed: {decided.why}")
    if outcome is not CaseSettleOutcome.SETTLED:
        # The user's: the judge or the check said so, nothing allows what it orders, or
        # it came back too late.
        return None
    return Decision(decided.judgement, case_id)


def _read(
    handed: HandOff,
    terms: CaseTerms,
    answers: tuple[StandingAnswer, ...],
    repos: tuple[ShownRepo, ...],
) -> tuple[JudgeInput, CheckInput]:
    """What the judge and the check are shown, with the files of the session's
    directory.

    Raises:
        StandInError: A rules or memory file is not UTF-8 text.
    """
    cwd = Path(handed.cwd)
    known = judge_input(
        handed.newest_first,
        handed.message,
        handed.cwd,
        standing=answers,
        said=terms.said,
        page_words=terms.page_words,
        rules=gather_rules(cwd),
        memory=gather_memory(cwd),
        repos=repos,
    )
    root = git_root(cwd)
    shown = check_input(
        handed.newest_first,
        terms.said,
        page_words=terms.page_words,
        page_words_left_out=terms.page_words_left_out,
        rules=gather_main_rules(cwd),
        root=None if root is None else str(root),
    )
    return known, shown


#: What ends the judging but not the turn: one stderr line, and exit 1.
_JUDGING_FAILURES: Final = (
    StandInError,
    AmoebaHomeError,
    PackageNotFoundError,  # no install record to choose the default home by
    OSError,
    json.JSONDecodeError,
    UnicodeDecodeError,  # the hook's input is not UTF-8
)


def _failed(error: Exception) -> int:
    """The process boundary: report once, and let the turn end as it would have."""
    sys.stderr.write(f"amoeba stand-in: {error}\n")
    return EXIT_FAILED


def run_stand_in(
    *,
    spawner: Spawner = start_child,
    ps_runner: PsRunner = subprocess.run,
    cf_run: CfRun = subprocess.run,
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
    decision: Decision | None = None
    failure: Exception | None = None
    try:
        decision = judge(hook_input, hook_order, cf_run)
    except _JUDGING_FAILURES as error:
        failure = error
    finally:
        report_turn_end(
            hook_input, None if decision is None else decision.judgement, end
        )
    if failure is not None:
        return _failed(failure)
    if decision is None:
        return EXIT_OK
    reason = reason_for(decision.judgement.decision, decision.case_id)
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}))
    return EXIT_OK
