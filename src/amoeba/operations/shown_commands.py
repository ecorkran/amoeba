"""The commands Amoeba shows for a question or a run, each defined once (383).

Built here and not in ``cli``, because the entries of ``needs_you`` carry them: the hub
makes the text and every door shows the same words. Every word that comes from a record
is quoted for a shell. What only the person has is a quoted ``"<...>"`` placeholder.
"""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import Final

from amoeba.operations.names import PROGRAM_NAME, OperationName
from amoeba.store.activity_position import record_text
from amoeba.store.models import QuestionKey
from amoeba.store.vocabulary import ActivityKind
from amoeba.upstream.squadron.resume_argv import resume_argv
from amoeba.upstream.squadron.run_outcome import SQ_EXECUTABLE

ANSWER_PLACEHOLDER: Final = '"<your answer>"'
REASON_PLACEHOLDER: Final = '"<why it is closed>"'
JSON_FLAG: Final = "-j"
ALL_FLAG: Final = "--all"
RECOMMENDED_FLAG: Final = "--recommended"

VIEW_COMMAND: Final = "view"
#: Opens the page. It is no operation: it has no tool, and its result is the page.
VIEW_SHOWN: Final = f"{PROGRAM_NAME} {VIEW_COMMAND}"

_CARRY_STOP: Final = "carry-stop"

#: Squadron's command that removes a run's record; it previews without ``--yes``.
SQ_RUNS_PRUNE_WORDS: Final = ("runs", "prune")


def amoeba_command(name: OperationName, *words: str) -> str:
    """``amoeba <operation> <words>``: the words are quoted by the caller."""
    return " ".join((PROGRAM_NAME, name.cli_name, *words))


def case_command(case_id: int) -> str:
    """``amoeba activity case:<number>``: the case in full (320)."""
    return amoeba_command(OperationName.ACTIVITY, _case_word(case_id))


def answer_command(key: QuestionKey) -> str:
    return amoeba_command(
        OperationName.ANSWER,
        shlex.quote(key.run_id),
        "--paused-at",
        shlex.quote(key.paused_at),
        "--text",
        ANSWER_PLACEHOLDER,
    )


def answer_case_command(case_id: int) -> str:
    return amoeba_command(
        OperationName.ANSWER, _case_word(case_id), "--text", ANSWER_PLACEHOLDER
    )


def take_recommendation_command(case_id: int) -> str:
    """The answer that does what Amoeba recommends (324, D4)."""
    return amoeba_command(OperationName.ANSWER, _case_word(case_id), RECOMMENDED_FLAG)


def dismiss_case_command(case_id: int) -> str:
    return amoeba_command(OperationName.DISMISS, _case_word(case_id))


def dismiss_command(key: QuestionKey) -> str:
    return amoeba_command(
        OperationName.DISMISS,
        shlex.quote(key.run_id),
        "--paused-at",
        shlex.quote(key.paused_at),
        "--reason",
        REASON_PLACEHOLDER,
    )


def handle_pause_command(run_id: str, directory: Path | None) -> str:
    """``handle-pause`` for a run; it must run in the run's own checkout."""
    command = amoeba_command(OperationName.HANDLE_PAUSE, shlex.quote(run_id))
    if directory is None:
        return command
    return _in_directory(directory, command)


def status_command(*, as_json: bool = False) -> str:
    return amoeba_command(OperationName.STATUS, *([JSON_FLAG] if as_json else []))


def resume_run_command(directory: Path, run_id: str) -> str:
    """Squadron's plain resume of a paused run, from the run's own checkout."""
    return _in_directory(directory, shlex.join(resume_argv(run_id, None)))


def prune_run_command(run_id: str) -> str:
    """Squadron's preview of removing a run; it says itself how to remove it."""
    return shlex.join((SQ_EXECUTABLE, *SQ_RUNS_PRUNE_WORDS, run_id))


def carry_stop_command(mandate_id: int) -> str:
    """Ends a mandate; its run under way goes on (325, D3)."""
    return " ".join((PROGRAM_NAME, _CARRY_STOP, str(mandate_id)))


def carry_on_again_command(
    directory: str, conversation_id: str, initiative: int
) -> str:
    """Starts the session that carries a mandate again, and with it, at the end of its
    turn, the next step (325, D9)."""
    message = f"Carry on with initiative {initiative}."
    words = ("claude", "--resume", conversation_id, message)
    return _in_directory(Path(directory), shlex.join(words))


def _case_word(case_id: int) -> str:
    """``case:<number>``, which ``answer``, ``dismiss`` and ``activity`` take."""
    return record_text(ActivityKind.CASE, case_id)


def _in_directory(directory: Path, command: str) -> str:
    return f"cd {shlex.quote(str(directory))} && {command}"
