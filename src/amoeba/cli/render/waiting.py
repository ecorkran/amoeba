"""The text of ``status`` (slice 229, D2, D3): what needs the PM.

Sections, in this order, each left out when empty: **Waiting on you**, **Paused, not
handled**, **Unplaced runs**, **Problems**. With nothing in any of them it prints
``Nothing needs you.``. What this call closed comes next (the status document carries
it once), then **Requests** and **Rejected calls** (``cli/render/messages``), which are
not things that need the PM. With ``--all`` each unplaced run is printed and every
other run follows under its member (269 D6).
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.cli.render.commands import (
    answer_command,
    dismiss_command,
    handle_pause_command,
    status_command,
)
from amoeba.cli.render.here import here_line
from amoeba.cli.render.machines import (
    other_machines,
    runs_on_other_machines_section,
    upgrade_lines,
)
from amoeba.cli.render.messages import message_sections
from amoeba.cli.render.scope import StatusScope, status_scope
from amoeba.cli.render.sessions import sessions_section
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.text import (
    SEPARATOR,
    command_line,
    how_long,
    indented,
    prose_line,
    was_cut,
)
from amoeba.cli.render.waking import waking_section
from amoeba.operations.calls_log import CallEntry
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.status_models import (
    RunEntry,
    StatusOutcome,
    StatusResult,
    UnplacedReason,
    UnplacedRunEntry,
    WaitingEntry,
    WaitingRunState,
)
from amoeba.operations.status_runs import HANDLED_BY_HANDLE_PAUSE
from amoeba.store.models import QuestionKey

#: Section titles. Each that is about members ends in what it covers (269 D3).
WAITING_ON_YOU: Final = "Waiting on you"
PAUSED_NOT_HANDLED: Final = "Paused, not handled"
CLOSED_BY_THIS_CHECK: Final = "Closed by this check"
OTHER_RUNS: Final = "Other runs"
#: Unplaced runs are the calling machine's, whatever programs are asked for.
UNPLACED_RUNS: Final = "Unplaced runs: this machine"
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
#: One line on how an unplaced run leaves the list; short enough not to be cut.
NO_AMOEBA_RECORD: Final = (
    "Amoeba has no record of it; it leaves the list when Squadron stops listing it"
)
#: The count line for those runs in the default view.
NO_RECORD_COUNT_TEXT: Final = (
    "Amoeba has no record of; each leaves when Squadron stops listing it"
)
CLEARS_ON_LISTING: Final = {
    UnplacedReason.LOOKUP_FAILED: "clears once `cf` answers; run this again:",
    UnplacedReason.NO_DIRECTORY: NO_AMOEBA_RECORD,
    UnplacedReason.DIRECTORY_MISSING: NO_AMOEBA_RECORD,
}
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
        lines = [prose_line(f"rejected: {code}: ", p) for p in result.problems]
        return "\n".join(lines) + "\n"
    scope = status_scope(result)
    sections = _needs(result, scope, now, expand=expand)
    versioned = _version_sections(result, scope, now=now, home=home, paint=paint)
    sections.extend(_others(result, scope, now, versioned, expand=expand))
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
    result: StatusResult, scope: StatusScope, now: datetime, *, expand: bool
) -> list[Section]:
    """What needs the PM; ``Nothing needs you.`` when there is none."""
    needs = [
        (_waiting(scope, now), Tone.ATTENTION),
        (_paused(scope), Tone.ATTENTION),
        (_unplaced(result.unplaced_runs, expand=expand), Tone.HEADING),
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
) -> list[Section]:
    """The sections after what needs the PM, in order."""
    found = [
        _closed_now(result, scope),
        *message_sections(scope, now),
        *versioned,
        waking_section(scope, now),
    ]
    if expand:
        found.append(_other_runs(scope))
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
    marked = (
        elsewhere
        if any(machine.behind for machine in other_machines(result))
        else sessions
    )
    marked.extend(upgrade_lines(result))
    return [sessions, elsewhere]


def _waiting(scope: StatusScope, now: datetime) -> list[str]:
    lines: list[str] = []
    cut_question = False
    for placed in scope.members:
        name = placed.status.member.name
        for entry in placed.status.waiting_on_pm:
            lines.extend(_waiting_entry(name, entry, now))
            cut_question |= was_cut(QUESTION_PREFIX, entry.question)
    if not lines:
        return []
    notes = (indented(note) for note in WAITING_NOTES)
    section = [scope.title(WAITING_ON_YOU), *lines, *notes]
    if cut_question:
        section.append(indented("A question cut with … is whole in:"))
        section.append(command_line(status_command(as_json=True)))
    return section


def _waiting_entry(name: str, entry: WaitingEntry, now: datetime) -> list[str]:
    key = QuestionKey(entry.run_id, entry.paused_at)
    reason = "(none recorded)"
    if entry.waiting_reason is not None:
        reason = entry.waiting_reason.value
        if entry.waiting_detail:
            reason += f": {entry.waiting_detail}"
    heading = [name, entry.run_id, how_long(entry.since, now)]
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
            if _is_unhandled(run):
                lines.extend(_paused_entry(placed.status.member.name, run))
    return [scope.title(PAUSED_NOT_HANDLED), *lines] if lines else []


def _is_unhandled(run: RunEntry) -> bool:
    return isinstance(run.pause, PauseClass) and run.pause in HANDLED_BY_HANDLE_PAUSE


def _paused_entry(name: str, run: RunEntry) -> list[str]:
    assert isinstance(run.pause, PauseClass)
    lines = [
        indented(SEPARATOR.join((name, run.run_id, PAUSE_MEANING[run.pause]))),
    ]
    if run.pause in SHOWS_LAST_CALL and run.last_call is not None:
        lines.append(prose_line(indented("last call: ", 2), _call_text(run.last_call)))
    directory = None if run.next is None else run.next.directory
    lines.append(indented("run it in the run's checkout:", 2))
    lines.append(command_line(handle_pause_command(run.run_id, directory), 3))
    return lines


def _call_text(call: CallEntry) -> str:
    when = call.at.strftime("%Y-%m-%d %H:%M")
    if call.error is not None:
        what = f"error {call.error}"
    else:
        what = (call.outcome or "") + (f" ({call.reason})" if call.reason else "")
    return " ".join(part for part in (when, what, call.detail) if part)


def _unplaced(runs: tuple[UnplacedRunEntry, ...], *, expand: bool) -> list[str]:
    """Each run on its own, except runs Amoeba has no record of: with ``expand`` false
    (the default view) those are one count, as nothing can be done about them."""
    lines: list[str] = []
    no_record = 0
    for run in runs:
        if not expand and run.reason is not UnplacedReason.LOOKUP_FAILED:
            no_record += 1
            continue
        lines.append(indented(SEPARATOR.join((run.run_id, run.reason.value))))
        if run.detail:
            lines.append(prose_line(indented("detail: ", 2), run.detail))
        lines.append(prose_line(indented("", 2), CLEARS_ON_LISTING[run.reason]))
        if run.reason is UnplacedReason.LOOKUP_FAILED:
            lines.append(command_line(status_command(), 3))
    if no_record:
        noun = "run" if no_record == 1 else "runs"
        lines.append(indented(f"{no_record} {noun} {NO_RECORD_COUNT_TEXT}"))
        lines.append(indented("to see each one:", 2))
        lines.append(command_line(status_command(show_all=True), 3))
    return [UNPLACED_RUNS, *lines] if lines else []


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


def _other_runs(scope: StatusScope) -> list[str]:
    lines: list[str] = []
    for placed in scope.members:
        others = [run for run in placed.status.runs if not _is_unhandled(run)]
        if not others:
            continue
        lines.append(indented(placed.status.member.name))
        lines.extend(_run_line(run) for run in others)
    return [scope.title(OTHER_RUNS), *lines] if lines else []


def _run_line(run: RunEntry) -> str:
    pause = run.pause.value if run.pause is not None else None
    parts = [run.run_id, run.status, *([pause] if pause else [])]
    return prose_line(indented("", 2), SEPARATOR.join(parts))
