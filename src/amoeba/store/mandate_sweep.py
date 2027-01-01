"""The sweep of the mandates: what no turn's end recorded (slice 325, D7, D9).

A mandate that nothing moved until its time was over ends, and one whose session is gone
is held. ``_due`` decides for one mandate, for the sweep and for the check whether there
is anything to sweep.

The store imports no wording from ``operations``, so the two questions that the sweep
asks are worded here.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from enum import Enum, auto
from typing import TYPE_CHECKING

from amoeba.store import sql_mandates
from amoeba.store.case_sessions import live_session_of
from amoeba.store.case_values import CaseNeeds, CaseReason
from amoeba.store.cases import open_mandate_case
from amoeba.store.machine_runs import ReportedRunning
from amoeba.store.mandate_ends import Hold, case_about, end, hold
from amoeba.store.mandate_steps import claimed_step
from amoeba.store.mandate_values import HoldReason, MandateEnd, MandateState
from amoeba.store.mandates import mandates_not_ended, set_lost_at
from amoeba.store.row_values import encode_timestamp, integer

if TYPE_CHECKING:
    from amoeba.store.mandate_rows import Mandate
    from amoeba.store.store import Transaction
    from amoeba.store.sweep_times import SweepTimes


class _Act(Enum):
    """What the sweep does with a mandate, but for noting when its session was lost."""

    AGE = auto()
    HOLD = auto()


def sweep_mandates(transaction: Transaction, now: datetime, times: SweepTimes) -> None:
    """End, hold or note what is due, then delete the ended ones past their keep
    time."""
    closes_at = now + timedelta(days=times.open_days)
    expires_at = now + timedelta(days=times.keep_days)
    running = ReportedRunning(transaction)
    for mandate in mandates_not_ended(transaction):
        due = _due(transaction, mandate, now, times, running)
        if due is _Act.AGE:
            # At the time it fell due, as a case that ages does.
            end(transaction, mandate, MandateEnd.AGED, mandate.closes_at)
            open_mandate_case(
                transaction,
                case_about(
                    mandate, _aged_question(mandate, times), None, CaseNeeds.DECISION
                ),
                CaseReason.MANDATE_ENDED,
                now=now,
                closes_at=closes_at,
                expires_at=expires_at,
            )
        elif due is _Act.HOLD:
            hold(
                transaction,
                mandate,
                _session_gone(mandate),
                now=now,
                closes_at=closes_at,
                expires_at=expires_at,
            )
        elif due != mandate.lost_at:
            set_lost_at(transaction, mandate.mandate_id, due)
    kept_since = _kept_since(now, times)
    transaction.execute(sql_mandates.DELETE_STEPS_OF_OLD_MANDATES, (kept_since,))
    transaction.execute(sql_mandates.DELETE_OLD_MANDATES, (kept_since,))


def mandates_due(transaction: Transaction, now: datetime, times: SweepTimes) -> bool:
    """Whether ``sweep_mandates`` has anything to do; reads only."""
    running = ReportedRunning(transaction)
    if any(
        _due(transaction, mandate, now, times, running) != mandate.lost_at
        for mandate in mandates_not_ended(transaction)
    ):
        return True
    row = transaction.execute(
        sql_mandates.SELECT_OLD_MANDATE, (_kept_since(now, times),)
    ).fetchone()
    if row is None:
        raise AssertionError("the due check of the mandates returned no row")
    return integer(row[0], "sweep due") == 1


def _due(
    transaction: Transaction,
    mandate: Mandate,
    now: datetime,
    times: SweepTimes,
    running: ReportedRunning,
) -> _Act | datetime | None:
    """What is due for one mandate that has not ended: to end it, to hold it, or else
    the ``lost_at`` it should have.

    While the machine reports that the run of the claimed step goes, nothing could be
    started, and a second session would be in its way: the wait begins again with each
    such report.
    """
    if mandate.closes_at <= now:
        return _Act.AGE
    conversation = mandate.terms.conversation_id
    if live_session_of(transaction, conversation, now, times.stale_seconds):
        return None
    lost_at = mandate.lost_at or now
    step = claimed_step(transaction, mandate.mandate_id)
    if step is not None:
        running_at = running.at(mandate.terms.machine, step.run_id)
        if running_at is not None:
            lost_at = max(lost_at, running_at)
    waited = now - lost_at >= timedelta(seconds=times.silent_seconds)
    if waited and mandate.state is MandateState.STANDING:
        return _Act.HOLD
    return lost_at


def _kept_since(now: datetime, times: SweepTimes) -> str:
    return encode_timestamp(now - timedelta(days=times.keep_days))


def _session_gone(mandate: Mandate) -> Hold:
    return Hold(
        HoldReason.SESSION_ENDED,
        f"The session that carries initiative {mandate.terms.initiative} is not "
        "running. Start it again to go on.",
        None,
    )


def _aged_question(mandate: Mandate, times: SweepTimes) -> str:
    days = "a day" if times.open_days == 1 else f"{times.open_days} days"
    return (
        f"Carrying on with initiative {mandate.terms.initiative} has ended: nothing "
        f"went on with it for {days}. Should the session carry on with it again?"
    )
