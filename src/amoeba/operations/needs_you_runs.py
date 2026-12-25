"""Each machine's paused runs as entries of ``needs_you`` (slice 383, D2).

A machine's stored report is judged when it is read, never when it is stored. Whose run
it is comes from that machine's own checkouts, by ``place_runs``' rules; a run in a
project that is no member's is left out there. Nothing here asks a machine anything.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Final

from pydantic import ValidationError

from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouRun,
)
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.runs_document import OpenRun, RunsDocument
from amoeba.operations.shown_commands import prune_run_command, status_command
from amoeba.operations.status_models import UnplacedReason
from amoeba.operations.status_placement import PlacedRun, place_runs
from amoeba.store.checkouts import checkouts_on_machine
from amoeba.store.machine_runs import all_machine_runs
from amoeba.store.models import Member
from amoeba.store.programs import get_member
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


@dataclass(frozen=True)
class MachineReport:
    """One machine's stored report, read: its runs, or why there are none."""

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


def read_reports(transaction: Transaction) -> dict[int, MachineReport]:
    """Every stored report by its machine's id. One that cannot be read holds no runs
    and says why, so it hides no other machine's."""
    found: dict[int, MachineReport] = {}
    for stored in all_machine_runs(transaction):
        try:
            document = RunsDocument.model_validate_json(stored.document)
            problem = document.listing_problem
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
