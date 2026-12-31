"""Each machine's paused runs as entries of ``needs_you`` (slice 383, D2).

A machine's stored report is judged when it is read, against the questions on record
now: a run whose question was recorded after the report is not listed twice. The judging
is ``status``'s own (``pause_of``). Whose run it is comes from that machine's own
checkouts, by ``place_runs``' rules; a run in a project that is no member's is left out
there. Nothing here asks a machine anything.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Final

from pydantic import ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.operations.needs_you_members import ShownMember, ShownMembers
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouRun,
    Stalls,
)
from amoeba.operations.pause_class import PauseClass
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.runs_document import (
    LeftOut,
    OpenRun,
    RunsDocument,
    left_out_text,
)
from amoeba.operations.shown_commands import (
    handle_pause_command,
    prune_run_command,
    resume_run_command,
    status_command,
)
from amoeba.operations.status_models import RunFileUnreadable, UnplacedReason
from amoeba.operations.status_placement import PlacedRun, place_runs
from amoeba.operations.status_runs import held_request_states, pause_of
from amoeba.operations.steps.limits import pause_claim_seconds
from amoeba.store.checkouts import checkouts_on_machine
from amoeba.store.machine_runs import all_machine_runs
from amoeba.store.mandate_waits import paused_runs_asked_about
from amoeba.store.models import Member
from amoeba.store.programs import get_member
from amoeba.store.questions import latest_rows_of_runs
from amoeba.store.store import Transaction
from amoeba.upstream.squadron.checkpoint_kind import (
    CheckpointKind,
    parse_checkpoint_kind,
)

#: What an entry says of a run no member could be found for.
UNPLACED_PROBLEM: Final = {
    UnplacedReason.NO_DIRECTORY: "Squadron recorded no directory for it",
    UnplacedReason.DIRECTORY_MISSING: "its directory is gone",
    UnplacedReason.LOOKUP_FAILED: "`cf` could not look up its directory",
}


#: The pauses that need a person, by D2's table. In every other class a question is on
#: record for the pause, or the agent driving the run handles it.
NEEDS_A_PERSON: Final = frozenset(
    {
        PauseClass.OTHER_CHECKPOINT,
        PauseClass.NO_QUESTION_TEXT,
        PauseClass.UNHANDLED,
        RunFileUnreadable.RUN_FILE_UNREADABLE,
    }
)


@dataclass(frozen=True)
class MachineReport:
    """One machine's stored report, read: its runs, and why some or all are missing."""

    machine_id: int
    machine: str
    reported_at: datetime
    document: RunsDocument
    problem: str | None


@dataclass(frozen=True)
class UnplacedRun:
    """A paused run with no member, and why."""

    run: OpenRun
    reason: UnplacedReason
    #: For a failed lookup: the error text.
    detail: str | None


@dataclass(frozen=True)
class MachinePauses:
    """One machine's paused runs, placed by its own checkouts."""

    machine: str
    placed: tuple[PlacedRun, ...]
    unplaced: tuple[UnplacedRun, ...]

    @property
    def runs(self) -> tuple[OpenRun, ...]:
        return tuple(each.run for each in (*self.placed, *self.unplaced))


def paused_run_entries(
    transaction: Transaction,
    reports: Iterable[MachineReport],
    members: ShownMembers,
    config: UserConfig,
    now: datetime,
) -> list[NeedsYouEntry]:
    """Every paused run of the reports that needs a person, in no order. One that a held
    mandate asks about is left out: that question is an entry of its own (325, D7)."""
    machines = [place_paused(transaction, report) for report in reports]
    runs = [run for machine in machines for run in machine.runs]
    rows = latest_rows_of_runs(transaction, [run.run_id for run in runs])
    requests = held_request_states(transaction, rows, now)
    limit = pause_claim_seconds(config)
    asked_about = paused_runs_asked_about(transaction, now)
    entries: list[NeedsYouEntry] = []
    for machine in machines:
        for placed in machine.placed:
            if (machine.machine, placed.run.run_id) in asked_about:
                continue
            pause, detail = pause_of(placed.run, rows, requests, limit, now)
            if pause is not None and pause in NEEDS_A_PERSON:
                member = members.of(placed.member.project_id)
                entries.append(
                    _placed_entry(machine.machine, placed.run, pause, detail, member)
                )
        for unplaced in machine.unplaced:
            if (machine.machine, unplaced.run.run_id) in asked_about:
                continue
            pause, _ = pause_of(unplaced.run, rows, requests, limit, now)
            if pause is not None and pause in NEEDS_A_PERSON:
                entries.append(unplaced_entry(machine.machine, unplaced))
    return entries


def read_reports(transaction: Transaction) -> dict[int, MachineReport]:
    """Every stored report by its machine's id. One that cannot be read holds no runs
    and says why, so it hides no other machine's. One cut at its size limit says how
    many paused runs it left out."""
    found: dict[int, MachineReport] = {}
    for stored in all_machine_runs(transaction):
        try:
            document = RunsDocument.model_validate_json(stored.document)
            problem = document.listing_problem or left_out_text(
                LeftOut(paused=document.left_out.paused)
            )
        except ValidationError as error:
            document = RunsDocument()
            problem = "; ".join(validation_problems(error))
        found[stored.machine_id] = MachineReport(
            stored.machine_id, stored.machine, stored.reported_at, document, problem
        )
    return found


def place_paused(transaction: Transaction, report: MachineReport) -> MachinePauses:
    """The report's paused runs, each under the member whose checkout on that same
    machine it runs in: one path on two machines is two checkouts."""
    paused = {run.run_id: run for run in report.document.open_runs if run.is_paused}
    placement = place_runs(
        tuple(paused.values()), _members_by_checkout(transaction, report.machine_id)
    )
    return MachinePauses(
        machine=report.machine,
        placed=placement.placed,
        unplaced=tuple(
            UnplacedRun(paused[entry.run_id], entry.reason, entry.detail)
            for entry in placement.unplaced
        ),
    )


def _members_by_checkout(
    transaction: Transaction, machine_id: int
) -> dict[str, Member]:
    """The active members by the Context Forge project id of each checkout on the
    machine."""
    found: dict[str, Member] = {}
    for checkout in checkouts_on_machine(transaction, machine_id):
        member = get_member(transaction, checkout.member_id)
        if member is not None:
            found[checkout.cf_project_id] = member
    return found


def _placed_entry(
    machine: str,
    run: OpenRun,
    pause: PauseClass | RunFileUnreadable,
    detail: str | None,
    member: ShownMember,
) -> NeedsYouEntry:
    if run.working_directory is None:
        raise ValueError(f"run {run.run_id} was placed without a directory")
    directory = Path(run.working_directory)
    if pause is PauseClass.UNHANDLED:
        commands = (handle_pause_command(run.run_id, directory),)
    else:
        # ``handle-pause`` reads the run file, so it is not offered for an unreadable
        # one; the other pauses it does not act on.
        commands = (
            resume_run_command(directory, run.run_id),
            prune_run_command(run.run_id),
        )
    problem = run.run_file_problem
    if problem is None and pause is RunFileUnreadable.RUN_FILE_UNREADABLE:
        problem = detail
    return NeedsYouEntry(
        kind=NeedsYouKind.PAUSED_RUN,
        part=NeedsYouPart.BY_HAND,
        stalls=Stalls.RUN,
        since=_paused_since(run),
        member=member.name,
        programs=member.programs,
        machine=machine,
        text=_text_of(run),
        commands=commands,
        run_on=machine,
        run=_run_fields(run, problem),
    )


def unplaced_entry(machine: str, unplaced: UnplacedRun) -> NeedsYouEntry:
    """A run with no member. A failed lookup may answer at the next look; a run with
    nowhere to go can only be pruned."""
    run = unplaced.run
    looks_again = unplaced.reason is UnplacedReason.LOOKUP_FAILED
    told = UNPLACED_PROBLEM[unplaced.reason]
    if unplaced.detail is not None:
        told = f"{told}: {unplaced.detail}"
    if run.run_file_problem is not None:
        told = f"{told}; {run.run_file_problem}"
    return NeedsYouEntry(
        kind=NeedsYouKind.PAUSED_RUN,
        part=NeedsYouPart.BY_HAND,
        stalls=Stalls.RUN,
        since=_paused_since(run),
        member=None,
        programs=(),
        machine=machine,
        text=_text_of(run),
        commands=(status_command() if looks_again else prune_run_command(run.run_id),),
        run_on=machine,
        run=_run_fields(run, told),
    )


def _text_of(run: OpenRun) -> str | None:
    """The question an agent asked, or for any other pause why the run stopped."""
    checkpoint = run.checkpoint
    if checkpoint is not None and checkpoint.question is not None:
        kind = parse_checkpoint_kind(checkpoint.kind)
        if kind is CheckpointKind.AGENT_QUESTION:
            return checkpoint.question
    return run.stopped_because


def _paused_since(run: OpenRun) -> datetime | None:
    """When Squadron says the run paused, or ``None`` for no time and for text that is
    no time with a zone: the entry's ``run`` still holds the text."""
    if run.checkpoint is None or run.checkpoint.paused_at is None:
        return None
    try:
        since = datetime.fromisoformat(run.checkpoint.paused_at)
    except ValueError:
        return None  # not a time: the entry is listed with none, never dropped
    return None if since.tzinfo is None else since


def _run_fields(run: OpenRun, problem: str | None) -> NeedsYouRun:
    checkpoint = run.checkpoint
    return NeedsYouRun(
        run_id=run.run_id,
        paused_at=None if checkpoint is None else checkpoint.paused_at,
        directory=run.working_directory,
        pipeline=run.pipeline,
        checkpoint_kind=None if checkpoint is None else checkpoint.kind,
        problem=problem,
    )
