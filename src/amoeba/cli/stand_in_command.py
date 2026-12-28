"""``amoeba stand-in``: the Claude Code ``Stop`` hook's command line.

Claude Code runs it at the end of every agent turn, with the hook's JSON on stdin. When
the closing message hands the user something, the question is recorded as a case on the
hub, a model is asked whether the user's rules settle it, and its answer is recorded
(slice 320). Only when the hub has the decision on record does the hook print it, as a
``block`` whose reason is the stand-in's instruction, and the agent keeps working.
Otherwise it prints nothing and the turn ends. A turn can be sent back more than once,
up to ``MAX_DECISIONS_PER_TURN``, and only when the agent worked since the last decision
(``operations.turn_decisions``).

A failure (no hub, no model, a timeout, an unreadable reply) is one line on stderr and
exit 1, which Claude Code shows without stopping the session; the turn ends as it would
have.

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
import tempfile
import time
from dataclasses import dataclass, replace
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from typing import Any, Final

from amoeba.cli.help_format import add_command
from amoeba.cli.stand_in_case import (
    HandOff,
    conversation_of,
    decline_case,
    model_seconds,
    open_case,
    settle_case,
)
from amoeba.cli.stand_in_input import closing_message, transcript_path
from amoeba.cli.stand_in_report import TurnEnd, report_turn_end
from amoeba.cli.stand_in_rules import gather_memory, gather_rules
from amoeba.config.home import AmoebaHomeError
from amoeba.operations.client_process import PsRunner, find_client_process
from amoeba.operations.errors import ContextForgeError
from amoeba.operations.here import CfRun, gather_caller
from amoeba.operations.pm_requests import (
    agent_words_before_last_request,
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
    VerdictError,
    build_prompt,
    hands_off,
    reason_for,
    standing_lines,
    standing_quote,
    standing_shown,
)
from amoeba.operations.stand_in_reply import ModelReply, failure_words, read_reply
from amoeba.operations.stand_in_said import SessionSaid, choose_quote, session_said
from amoeba.operations.steps.models_cases import (
    CASE_TEXT_MAX_CHARS,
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
        except (OSError, subprocess.TimeoutExpired, UnicodeError) as error:
            # UnicodeError: half a character in the prompt, or a reply that is no UTF-8.
            raise StandInError(f"the model call failed: {error}") from error
    if completed.returncode != 0:
        why = failure_words(completed.stdout, completed.stderr)
        raise StandInError(f"the model call exited {completed.returncode}: {why}")
    try:
        return read_reply(completed.stdout)
    except VerdictError as error:
        raise StandInError(str(error)) from error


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
        StandInError: The model call failed, or the case could not be recorded.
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
    elapsed = (time.monotonic_ns() - started_ns) / _NS_PER_SECOND
    seconds = model_seconds(opened.terms.seconds, elapsed)
    return _decide(handed, opened.case, opened.terms, earlier.texts, seconds)


def _decide(
    handed: HandOff,
    case_id: int,
    terms: CaseTerms,
    decided: tuple[str, ...],
    seconds: float,
) -> Decision | None:
    """Ask the model about an open case and settle it; the decision, when it is on
    record as one."""
    answers = tuple(
        StandingAnswer(
            number=answer.number,
            reach=answer.reach.value,
            given=f"{answer.given_at:%Y-%m-%d}",
            text=answer.text,
        )
        for answer in terms.standing
    )
    said = session_said(terms.said, handed.messages, handed.newest_first)
    try:
        prompt = _prompt(handed, answers, said, decided)
        reply = ask_model(prompt, terms.model, seconds)
    except (StandInError, OSError) as error:
        settle_case(case_id, handed.conversation, CaseVerdict.FAILED, str(error))
        raise
    # The decision given is the one on record, so both are cut alike.
    text = reply.judgement.text[:CASE_TEXT_MAX_CHARS]
    answer = standing_shown(answers).get(reply.judgement.standing or 0)
    quote = choose_quote(reply.judgement, said)
    outcome = settle_case(
        case_id,
        handed.conversation,
        CaseVerdict(reply.judgement.verdict),
        text,
        standing=None if answer is None else answer.number,
        said=quote.number,
        cost_usd=reply.cost_usd,
        seconds=reply.seconds,
    )
    if outcome is not CaseSettleOutcome.SETTLED:
        return None  # the user's: the judge said so, or it came back too late
    # Quoted by the code, word for word, so the agent can check it (not the model's
    # paraphrase of it).
    quotes = ("" if answer is None else standing_quote(answer)) + quote.text
    return Decision(replace(reply.judgement, text=text, quotes=quotes), case_id)


def _prompt(
    handed: HandOff,
    answers: tuple[StandingAnswer, ...],
    said: SessionSaid,
    decided: tuple[str, ...],
) -> str:
    cwd = Path(handed.cwd)
    return build_prompt(
        requests=[message.words for message in handed.messages],
        answered=agent_words_before_last_request(handed.newest_first),
        message=handed.message,
        rules=gather_rules(cwd),
        memory=gather_memory(cwd),
        standing=standing_lines(answers),
        cwd=handed.cwd,
        said_numbers=said.numbers,
        dialogs=said.dialogs,
        decided=decided,
    )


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
