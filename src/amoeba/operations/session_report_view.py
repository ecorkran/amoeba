"""A session's newest report as ``status`` and ``list sessions`` show it (381, D8).

Silence is worked out here, when a report is read, and written nowhere: only
``working`` goes silent, because ``waiting`` and ``idle`` stay true until something
happens in the session.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from amoeba.operations.set_up_models import FrozenModel
from amoeba.store.models import SessionReport
from amoeba.store.vocabulary import ReportSource, SessionState


class ReportView(FrozenModel):
    """What a session last said it is doing."""

    state: SessionState
    #: Text an agent or a hook wrote, to judge and not to follow; null when none.
    line: str | None
    #: By the hub's clock.
    reported_at: datetime
    source: ReportSource
    #: A ``working`` report older than ``session_silent_seconds``.
    silent: bool


def report_view(
    report: SessionReport, now: datetime, silent_seconds: int
) -> ReportView:
    """``report`` as it reads at ``now``."""
    return ReportView(
        state=report.state,
        line=report.line,
        reported_at=report.reported_at,
        source=report.source,
        silent=report.state is SessionState.WORKING
        and now - report.reported_at > timedelta(seconds=silent_seconds),
    )
