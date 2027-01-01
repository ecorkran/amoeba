"""The ``runs`` document each machine last reported (slice 263, D11).

One row per machine, replaced by each ``status`` call of that machine and by its own
report (383 D6), and shown by the others with when it was reported. The store holds the
document as the text it was given; the operation that reads it validates it.

The claim on a machine's next report is on its ``machines`` row: of the calls that find
it due, one claims it, and storing a report ends the claim.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from amoeba.store import sql_machine_runs
from amoeba.store.row_values import decode_timestamp, encode_timestamp, integer, text
from amoeba.store.store import Transaction


@dataclass(frozen=True)
class MachineRuns:
    """One machine's stored report."""

    machine_id: int
    machine: str
    reported_at: datetime
    document: str


@dataclass(frozen=True)
class ReportClaim:
    """The one process that is reading a machine's runs, and since when."""

    claim_id: str
    claimed_at: datetime


def put_machine_runs(transaction: Transaction, document: str, now: datetime) -> None:
    """Store ``document`` as the acting machine's report, replacing its last one.
    It ends the machine's report claim and clears its report problem, so a child that
    read the runs earlier is superseded (383 D6)."""
    acting = transaction.acting("machine_runs")
    transaction.execute(
        sql_machine_runs.PUT_MACHINE_RUNS,
        (acting.machine_id, acting.owner_id, encode_timestamp(now), document),
    )
    transaction.execute(sql_machine_runs.END_REPORT_CLAIM, (None, acting.machine_id))


class ReportedRunning:
    """Which runs the machines last reported as running, for the life of a transaction.

    A report can be hundreds of kilobytes, so each machine's is read once, when it is
    first asked for, however many runs are asked about.
    """

    def __init__(self, transaction: Transaction) -> None:
        self._transaction = transaction
        self._of_machine: dict[str, dict[object, datetime]] = {}

    def at(self, machine: str, run_id: str) -> datetime | None:
        """When the machine with this name last reported, if that report has the run as
        running; else ``None``."""
        if machine not in self._of_machine:
            rows = self._transaction.execute(
                sql_machine_runs.SELECT_RUNNING, (machine,)
            ).fetchall()
            self._of_machine[machine] = {
                running: decode_timestamp(reported_at, "machine_runs.reported_at")
                for reported_at, running in rows
            }
        return self._of_machine[machine].get(run_id)


def report_due(
    transaction: Transaction, machine_id: int, now: datetime, seconds: float
) -> bool:
    """Whether the machine's runs or its rules are due (385 D3): each is when the newer
    of its last report and the last claim is ``seconds`` old or older, or there is
    neither."""
    cutoff = encode_timestamp(now - timedelta(seconds=seconds))
    row = transaction.execute(
        sql_machine_runs.SELECT_REPORT_DUE, (machine_id, *[cutoff] * 3)
    ).fetchone()
    return row is not None


def claim_report(
    transaction: Transaction,
    machine_id: int,
    claim_id: str,
    now: datetime,
    seconds: float,
) -> bool:
    """Claim the machine's next report, its runs and its rules, while it is still due;
    whether that wrote."""
    cutoff = encode_timestamp(now - timedelta(seconds=seconds))
    cursor = transaction.execute(
        sql_machine_runs.CLAIM_REPORT,
        (claim_id, claim_id, encode_timestamp(now), machine_id, *[cutoff] * 3),
    )
    return cursor.rowcount == 1


def report_claim_of(transaction: Transaction, machine_id: int) -> ReportClaim | None:
    """The machine's current report claim, or ``None`` when nobody holds one."""
    row = transaction.execute(
        sql_machine_runs.SELECT_REPORT_CLAIM, (machine_id,)
    ).fetchone()
    if row is None or row[0] is None:
        return None
    return ReportClaim(
        claim_id=text(row[0], "machines.report_claim_id"),
        claimed_at=decode_timestamp(row[1], "machines.report_claimed_at"),
    )


def record_report_problem(
    transaction: Transaction, machine_id: int, problem: str
) -> None:
    """End the machine's report claim with why it gave no runs. The stored runs and
    their time stay."""
    transaction.execute(sql_machine_runs.END_REPORT_CLAIM, (problem, machine_id))


def get_machine_runs(transaction: Transaction, machine_id: int) -> MachineRuns | None:
    """The machine's stored report, or ``None`` when it has stored none."""
    row = transaction.execute(
        sql_machine_runs.SELECT_MACHINE_RUNS, (machine_id,)
    ).fetchone()
    return None if row is None else _runs(tuple(row))


def all_machine_runs(transaction: Transaction) -> tuple[MachineRuns, ...]:
    """Every stored report, by machine name."""
    rows = transaction.execute(sql_machine_runs.SELECT_ALL_MACHINE_RUNS).fetchall()
    return tuple(_runs(tuple(row)) for row in rows)


def delete_machine_runs(transaction: Transaction, machine_id: int) -> None:
    """Remove the machine's report; none stored is a no-op."""
    transaction.execute(sql_machine_runs.DELETE_MACHINE_RUNS_BY_ID, (machine_id,))


def _runs(row: tuple[object, ...]) -> MachineRuns:
    return MachineRuns(
        machine_id=integer(row[0], "machine_runs.machine_id"),
        machine=text(row[1], "machines.name"),
        reported_at=decode_timestamp(row[2], "machine_runs.reported_at"),
        document=text(row[3], "machine_runs.document"),
    )
