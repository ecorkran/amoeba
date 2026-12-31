"""What needs the PM, as text (slice 383, D1, D3): the whole of ``needs-you``, and the
**Needs you** section of ``status``. Pure: no I/O.

Each entry is a heading, its text and what clears it, naming the machine the commands
must run on. After the entries comes a line for each piece of work that waits for a
machine to call: the PM has nothing to decide there, and is given the command that ends
the wait. Prose is cut to the width, as everywhere; ``-j`` has it whole. A message of
the user's is whole here too, because the user may need to copy it (386, D6).
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from itertools import groupby
from typing import Final, Protocol

from amoeba.cli.render.needs_you_case import case_facts
from amoeba.cli.render.printable import printable, printable_model
from amoeba.cli.render.simple import rejected_text
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.text import (
    EVERY_PROGRAM,
    SEPARATOR,
    command_line,
    how_long,
    indented,
    prose_line,
    section_title,
    was_cut,
)
from amoeba.cli.render.user_message import user_message_lines
from amoeba.operations.names import OperationName
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouMachine,
    NeedsYouOutcome,
    NeedsYouPart,
    NeedsYouPeriod,
    NeedsYouResult,
    NeedsYouRun,
    NeedsYouSession,
    WaitingWork,
    WaitingWorkKind,
)
from amoeba.operations.shown_commands import JSON_FLAG, amoeba_command

NEEDS_YOU: Final = "Needs you"
NOTHING_NEEDS_YOU: Final = "Nothing needs you."
#: The heading of each part, in the order of the list (324, D1).
PART_WORDS: Final = {
    NeedsYouPart.DECIDE: "You decide",
    NeedsYouPart.RELEASE: "Ready to release",
    NeedsYouPart.BY_HAND: "Only you can do",
    NeedsYouPart.NO_QUESTION: "Waiting, with nothing asked",
}
KIND_WORDS: Final = {
    NeedsYouKind.CASE: "question",
    NeedsYouKind.QUESTION: "question",
    NeedsYouKind.SESSION: "session waiting",
    NeedsYouKind.UNDELIVERED_MESSAGE: "your message was not answered",
    NeedsYouKind.REFUSED_RESUME: "answer refused",
    NeedsYouKind.PAUSED_RUN: "paused run",
}
WORK_WORDS: Final = {
    WaitingWorkKind.ANSWER: "your answer is not handed back yet",
    WaitingWorkKind.QUESTION: "its answering stopped part-way",
}
NO_MEMBER: Final = "no member"
NO_MACHINE: Final = "its machine was removed"
NO_AGE: Final = "time not recorded"
NO_STOP_REASON: Final = "stop reason not recorded"
NO_SESSION_LINE: Final = "it did not say for what"
NEVER_CALLED: Final = "never called"
RUN_ANYWHERE: Final = "run on any machine:"
#: Under the entries, when one's text was cut.
CUT_NOTE: Final = (
    f"Cut text is whole in: {amoeba_command(OperationName.NEEDS_YOU, JSON_FLAG)}"
)
_DETAIL: Final = indented("", 2)


class WorkingMachine(Protocol):
    """A machine of ``needs_you`` or of ``status``: what its waiting work is shown
    with."""

    @property
    def name(self) -> str: ...
    @property
    def last_called_at(self) -> datetime | None: ...
    @property
    def waiting_work(self) -> tuple[WaitingWork, ...]: ...


def render_needs_you(
    result: NeedsYouResult, *, now: datetime, paint: Painter = PLAIN
) -> str:
    """The text of ``needs-you``."""
    if result.outcome is NeedsYouOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    lines = needs_you_lines(result.entries, result.machines, now)
    tone = Tone.ATTENTION if result.entries else Tone.OK
    blocks = [] if result.notice is None else [[result.notice]]
    blocks.append([paint(lines[0], tone), *lines[1:]])
    blocks.append(_report_lines(result.machines))
    blocks.append([_measure_line(period) for period in result.measure[:1]])
    return "\n\n".join("\n".join(block) for block in blocks if block) + "\n"


def needs_you_lines(
    entries: Sequence[NeedsYouEntry],
    machines: Sequence[WorkingMachine],
    now: datetime,
    *,
    covered: str = EVERY_PROGRAM,
    elsewhere: int = 0,
) -> list[str]:
    """The heading, or ``Nothing needs you.``; each entry under its part; how many
    are ``elsewhere``, in programs not ``covered``; and the work that waits for a
    machine."""
    lines = [section_title(NEEDS_YOU, covered) if entries else NOTHING_NEEDS_YOU]
    for part, listed in groupby(entries, key=lambda entry: entry.part):
        lines.append(PART_WORDS[part])
        for entry in listed:
            lines.extend(_entry_lines(entry, now))
    if any(was_cut(prefix, text) for each in entries for prefix, text in _prose(each)):
        lines.append(indented(CUT_NOTE))
    if elsewhere:
        command = amoeba_command(OperationName.NEEDS_YOU)
        lines.append(indented(f"{elsewhere} more in other programs: {command}"))
    for machine in machines:
        for work in machine.waiting_work:
            lines.extend(_work_lines(machine, work, now))
    return lines


def _entry_lines(entry: NeedsYouEntry, now: datetime) -> list[str]:
    heading = [
        KIND_WORDS[entry.kind],
        NO_MEMBER if entry.member is None else entry.member.name,
        NO_MACHINE if entry.machine is None else f"on {entry.machine}",
        NO_AGE if entry.since is None else how_long(entry.since, now),
    ]
    if entry.run is not None:
        heading.append(entry.run.run_id)
    if entry.case is not None:
        heading.append(f"case {entry.case.case}")
    lines = [indented(SEPARATOR.join(heading))]
    lines += [prose_line(prefix, text) for prefix, text in _prose(entry)]
    if entry.session is not None:
        lines.append(indented(_answer_there(entry.machine, entry.session), 2))
    if entry.message is not None:
        lines += user_message_lines(entry.message, 2)
    if entry.commands:
        where = RUN_ANYWHERE if entry.run_on is None else f"run on {entry.run_on}:"
        lines.append(indented(where, 2))
        lines += [command_line(command, 3) for command in entry.commands]
    return lines


def _answer_there(machine: str | None, session: NeedsYouSession) -> str:
    """The window a waiting session is answered in; its directory is never cut."""
    window = f"{session.client} on {machine}, {session.directory}"
    return f"answer it in that session: {window}"


def _prose(entry: NeedsYouEntry) -> list[tuple[str, str]]:
    """The entry's lines of prose, each its prefix and its text."""
    found = [(_DETAIL, text) for text in (_own_text(entry),) if text is not None]
    facts: tuple[tuple[str, str | None], ...] = ()
    if entry.run is not None:
        facts = _run_facts(entry.run)
    if entry.case is not None:
        # A recommendation is kept as the judge gave it, control characters included.
        facts = case_facts(printable_model(entry.case), entry.stalls)
    found += [
        (f"{_DETAIL}{label}: ", text) for label, text in facts if text is not None
    ]
    return found


def _own_text(entry: NeedsYouEntry) -> str | None:
    """What the entry says; what stands for it when it says nothing; or ``None`` when
    its problem says why there is nothing, or a message is shown as its own block."""
    if entry.text is not None:
        return printable(entry.text)
    if entry.message is not None:
        return None
    if entry.kind is NeedsYouKind.SESSION:
        return NO_SESSION_LINE
    if entry.run is not None and entry.run.problem is not None:
        return None
    return NO_STOP_REASON


def _run_facts(run: NeedsYouRun) -> tuple[tuple[str, str | None], ...]:
    reason = None if run.waiting_reason is None else run.waiting_reason.value
    if reason is not None and run.waiting_detail:
        reason = f"{reason}: {run.waiting_detail}"
    return (
        ("reason", reason),
        ("stopped at", run.checkpoint_kind),
        ("pipeline", run.pipeline),
        ("your answer", run.answer),
        ("refused", run.resume_detail),
        ("problem", run.problem),
    )


def _work_lines(machine: WorkingMachine, work: WaitingWork, now: datetime) -> list[str]:
    """One line saying what waits, and the command that ends the wait without the
    machine."""
    called = (
        NEVER_CALLED
        if machine.last_called_at is None
        else f"last called {how_long(machine.last_called_at, now)} ago"
    )
    told = f"waits for {machine.name} ({called}): {WORK_WORDS[work.kind]}"
    return [
        indented(SEPARATOR.join((told, work.member.name, work.run_id))),
        *(command_line(command) for command in work.commands),
    ]


def _measure_line(newest: NeedsYouPeriod) -> str:
    """What became of the questions of the last 24 hours (324, D8)."""
    return (
        f"last 24 hours: {newest.reached} reached you, "
        f"{newest.took_recommendation} answered as recommended, "
        f"{newest.settled} settled without you"
    )


def _report_lines(machines: Sequence[NeedsYouMachine]) -> list[str]:
    """Each machine whose paused runs may be missing above, and why."""
    lines: list[str] = []
    for machine in machines:
        if machine.runs_problem is not None:
            lines.append(
                prose_line(
                    f"{machine.name}: runs may be missing: ", machine.runs_problem
                )
            )
        elif machine.runs_reported_at is None:
            lines.append(f"{machine.name} has never reported its runs.")
    return lines
