"""The report of a turn's end, made once the stand-in has judged it (slice 381, D5).

The child is the one ``report-turn`` starts. A failure is a line in the report log.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from amoeba.cli.hook_support import logged_reason, named_text
from amoeba.cli.report_turn_command import (
    REPORT_FAILED,
    TurnReport,
    log_unrecorded,
    session_named,
    start_report_child,
)
from amoeba.cli.stand_in_input import closing_message
from amoeba.cli.turn_events import turn_end
from amoeba.operations.client_process import ClientProcessMissing
from amoeba.operations.processes import Spawner
from amoeba.operations.stand_in import Judgement, StandInError


@dataclass(frozen=True)
class TurnEnd:
    """What the report of a turn's end needs from before the judgement."""

    #: Taken first, so a prompt sent while the model is asked is the later one (D4).
    hook_order: int
    client: int | ClientProcessMissing
    spawner: Spawner


def report_turn_end(
    hook_input: dict[str, Any],
    judgement: Judgement | None,
    end: TurnEnd,
    step_line: str | None = None,
) -> None:
    """Start the child that reports the turn's end, with ``step_line`` for a session
    that was given the next step of its mandate. Never raises and never prints: the
    stand-in's own output and exit code must not depend on it."""
    session: str | None = None
    try:
        session = session_named(hook_input)
        try:
            message = closing_message(hook_input)
        except (StandInError, OSError):
            message = None  # an unreadable message still ends the turn: no line
        state, line = turn_end(judgement, message, step_line)
        start_report_child(
            TurnReport(state, line, end.hook_order, end.client, session),
            Path(named_text(hook_input, "cwd")),
            end.spawner,
        )
    except Exception as error:  # noqa: BLE001 - the process boundary of the report
        try:
            log_unrecorded(session, REPORT_FAILED, logged_reason(error))
        except Exception:  # noqa: BLE001 - as above
            # There is no log to write to (no home, a full disk), and stderr is the
            # stand-in's own: nothing is left to say it with.
            return
