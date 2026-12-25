"""The text of ``status`` (slice 229, D2, D3): what needs the PM.

Sections, in this order, each left out when empty: **Waiting on you**, **Paused, not
handled**, **Unplaced runs**, **Problems**. With nothing in any of them it prints
``Nothing needs you.``. What this call closed comes next (the status document carries
it once), then **Requests** and **Rejected calls** (``cli/render/messages``), which are
not things that need the PM. With ``--all`` each unplaced run is listed and a table of
every other run comes last (``cli/render/runs``, 269 D6).
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.cli.render.here import here_line
from amoeba.cli.render.machines import (
    other_machines,
    runs_on_other_machines_section,
    upgrade_lines,
)
from amoeba.cli.render.messages import message_sections
from amoeba.cli.render.runs import (
    is_unhandled,
    other_runs_section,
    unplaced_section,
)
from amoeba.cli.render.scope import StatusScope, status_scope
from amoeba.cli.render.sessions import sessions_section
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.text import (
    SEPARATOR,
    TIME_FORMAT,
    command_line,
    how_long,
    indented,
    prose_line,
    was_cut,
)
from amoeba.cli.render.waking import waking_section
from amoeba.operations.calls_log import CallEntry
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.shown_commands import (
    answer_command,
    dismiss_command,
    handle_pause_command,
    status_command,
)
from amoeba.operations.status_models import (
    RunEntry,
    StatusOutcome,
    StatusResult,
    WaitingEntry,
    WaitingRunState,
)
from amoeba.store.models import QuestionKey
from amoeba.wire.protocol import HUB_OLDER_MESSAGE

#: Section titles. Each that is about members ends in what it covers (269 D3).
WAITING_ON_YOU: Final = "Waiting on you"
PAUSED_NOT_HANDLED: Final = "Paused, not handled"
CLOSED_BY_THIS_CHECK: Final = "Closed by this check"
PROBLEMS: Final = "Problems"
QUESTION_PREFIX: Final = indented("question: ", 2)
NOTHING_NEEDS_YOU: Final = "Nothing needs you."
#: What a run paused in each class that ``handle-pause`` acts on has come to.
PAUSE_MEANING: Final = {
    PauseClass.UNHANDLED: "the hook did not run",
    PauseClass.CLAIM_STALE: "answering stopped part-way",
    PauseClass.ANSWERED_UNRESUMED: "an answer was recorded but not delivered",
}
#: Classes whose newest calls-log line shows why a hook missed.
SHOWS_LAST_CALL: Final = frozenset({PauseClass.UNHANDLED, PauseClass.CLAIM_STALE})
RUN_STATE_TEXT: Final = {
    WaitingRunState.AT_PAUSE: None,
    WaitingRunState.MOVED_ON: "the run has moved on",
    WaitingRunState.NOT_LISTED: "Squadron no longer lists the run",
    WaitingRunState.OTHER_MACHINE: "the run is on another machine",
}
WAITING_NOTES: Final = (
    "A fixed rules file or a raised size cap helps the next question, not these.",
    "A waiting question clears with an answer or a dismiss, or closes when its run "
    "moves on.",
)


def render_waiting(
    result: StatusResult,
    *,
    now: datetime,
    home: Path,
    expand: bool = False,
    paint: Painter = PLAIN,
) -> str:
    """The text of a ``status`` result, and of a rejected ``list``.

    ``home`` is the calling user's, for the paths on this machine. ``expand``
    (``--all``) prints each unplaced run and the other runs. ``paint`` colors each
    section's heading (its first line) and the tables; the plain text is otherwise the
    same.
    """
    if result.outcome is StatusOutcome.REJECTED:
        code = "" if result.rejection is None else result.rejection.value
        lines = [
            # The hub-older line is the program's own text, so it is never cut.
            problem
            if problem == HUB_OLDER_MESSAGE
            else prose_line(f"rejected: {code}: ", problem)
            for problem in result.problems
        ]
        return "\n".join(lines) + "\n"
    scope = status_scope(result)
    sections = _needs(result, scope, now, expand=expand, paint=paint)
    versioned = _version_sections(result, scope, now=now, home=home, paint=paint)
    sections.extend(_others(result, scope, now, versioned, expand=expand, paint=paint))
    blocks = [
        "\n".join([paint(section[0], tone), *section[1:]]) for section, tone in sections
    ]
    if result.notice is not None:
        blocks.insert(0, result.notice)
    if result.here is not None:
        blocks.insert(0, here_line(result.here))
    return "\n\n".join(blocks) + "\n"


#: A section's lines, the first being its heading, and the tone that heading takes.
Section = tuple[list[str], Tone]


def _needs(
    result: StatusResult,
    scope: StatusScope,
    now: datetime,
    *,
    expand: bool,
    paint: Painter,
) -> list[Section]:
    """What needs the PM; ``Nothing needs you.`` when there is none."""
    unplaced = unplaced_section(result.unplaced_runs, expand=expand, paint=paint)
    needs = [
        (_waiting(scope, now), Tone.ATTENTION),
        (_paused(scope), Tone.ATTENTION),
        (unplaced, Tone.HEADING),
        (_problems(result), Tone.ATTENTION),
    ]
    sections = [(section, tone) for section, tone in needs if section]
    return sections or [([NOTHING_NEEDS_YOU], Tone.OK)]


def _others(
    result: StatusResult,
    scope: StatusScope,
    now: datetime,
    versioned: list[list[str]],
    *,
    expand: bool,
    paint: Painter,
) -> list[Section]:
    """The sections after what needs the PM, in order."""
    found = [
        _closed_now(result, scope),
        *message_sections(scope, now, paint),
        *versioned,
        waking_section(scope, now),
    ]
    if expand:
        found.append(other_runs_section(scope, paint))
    return [(section, Tone.HEADING) for section in found if section]


def _version_sections(
    result: StatusResult,
    scope: StatusScope,
    *,
    now: datetime,
    home: Path,
    paint: Painter,
) -> list[list[str]]:
    """The two sections that show versions, with the lines about a version other than
    the hub's under the last of them that has one marked (269 D4)."""
    sessions = sessions_section(result, scope, now=now, home=home, paint=paint)
    elsewhere = runs_on_other_machines_section(result, now, paint)
    # There are lines only when a row is marked, so they never follow an empty section.
    notes = upgrade_lines(result)
    if any(machine.behind for machine in other_machines(result)):
        return [sessions, [*elsewhere, *notes]]
    return [[*sessions, *notes], elsewhere]


def _waiting(scope: StatusScope, now: datetime) -> list[str]:
    lines: list[str] = []
    cut_question = False
    for placed in scope.members:
        member = scope.block_member(placed)
        for entry in placed.status.waiting_on_pm:
            lines.extend(_waiting_entry(member, entry, now))
            cut_question |= was_cut(QUESTION_PREFIX, entry.question)
    if not lines:
        return []
    notes = (indented(note) for note in WAITING_NOTES)
    section = [scope.title(WAITING_ON_YOU), *lines, *notes]
    if cut_question:
        section.append(indented("A question cut with … is whole in:"))
        section.append(command_line(status_command(as_json=True)))
    return section


def _waiting_entry(member: list[str], entry: WaitingEntry, now: datetime) -> list[str]:
    key = QuestionKey(entry.run_id, entry.paused_at)
    reason = "(none recorded)"
    if entry.waiting_reason is not None:
        reason = entry.waiting_reason.value
        if entry.waiting_detail:
            reason += f": {entry.waiting_detail}"
    heading = [*member, entry.run_id, how_long(entry.since, now)]
    if entry.run_state is WaitingRunState.OTHER_MACHINE:
        heading.append(f"on {entry.machine}")
    lines = [
        indented(SEPARATOR.join(heading)),
        prose_line(indented("reason: ", 2), reason),
    ]
    run_state = RUN_STATE_TEXT[entry.run_state]
    if run_state is not None:
        detail = f" ({entry.detail})" if entry.detail else ""
        lines.append(prose_line(indented("run: ", 2), run_state + detail))
    if entry.machine is not None:
        lines.append(indented(_machine_text(entry), 2))
    lines += [
        prose_line(QUESTION_PREFIX, entry.question),
        indented("answer it, or close it without an answer:", 2),
        command_line(answer_command(key), 3),
        command_line(dismiss_command(key), 3),
    ]
    return lines


def _machine_text(entry: WaitingEntry) -> str:
    """``machine: <name>``; one on another machine says when it last called the hub,
    because an answer for it waits for that machine's next call (262 D7)."""
    if entry.machine_last_called_at is None:
        return f"machine: {entry.machine}"
    called = entry.machine_last_called_at
    return f"machine: {entry.machine} (last called the hub at {called})"


def _paused(scope: StatusScope) -> list[str]:
    lines: list[str] = []
    for placed in scope.members:
        for run in placed.status.runs:
            if is_unhandled(run):
                lines.extend(_paused_entry(scope.block_member(placed), run))
    return [scope.title(PAUSED_NOT_HANDLED), *lines] if lines else []


def _paused_entry(member: list[str], run: RunEntry) -> list[str]:
    assert isinstance(run.pause, PauseClass)
    lines = [
        indented(SEPARATOR.join((*member, run.run_id, PAUSE_MEANING[run.pause]))),
    ]
    if run.pause in SHOWS_LAST_CALL and run.last_call is not None:
        lines.append(prose_line(indented("last call: ", 2), _call_text(run.last_call)))
    directory = None if run.next is None else run.next.directory
    lines.append(indented("run it in the run's checkout:", 2))
    lines.append(command_line(handle_pause_command(run.run_id, directory), 3))
    return lines


def _call_text(call: CallEntry) -> str:
    when = call.at.strftime(TIME_FORMAT)
    if call.error is not None:
        what = f"error {call.error}"
    else:
        what = (call.outcome or "") + (f" ({call.reason})" if call.reason else "")
    return " ".join(part for part in (when, what, call.detail) if part)


def _problems(result: StatusResult) -> list[str]:
    found = [
        *([] if result.sweep_problem is None else [result.sweep_problem]),
        *result.file_problems,
        *result.problems,
    ]
    return [PROBLEMS, *(prose_line(indented(""), p) for p in found)] if found else []


def _closed_now(result: StatusResult, scope: StatusScope) -> list[str]:
    lines: list[str] = []
    for item in result.closed_now:
        how = item.closed_reason.value if item.closed_reason else "answer not delivered"
        lines.append(
            prose_line(
                indented(f"{item.member.name}{SEPARATOR}{item.run_id}{SEPARATOR}"),
                f"{how}: {item.closed_detail}",
            )
        )
    return [scope.title(CLOSED_BY_THIS_CHECK), *lines] if lines else []
