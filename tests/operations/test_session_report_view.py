"""A session's report as it is shown, and when it reads as silent (slice 381, D8)."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest
from store.message_support import NOW

from amoeba.operations.session_report_view import ReportView, report_view
from amoeba.store.models import SessionReport
from amoeba.store.vocabulary import ReportSource, SessionState

LIMIT = 3600


def _view(state: SessionState, age: timedelta) -> ReportView:
    reported_at: datetime = NOW - age
    report = SessionReport(
        report_id=1,
        session_id="session-1",
        member_id="member-1",
        machine="local",
        state=state,
        line="Reading the plan",
        source=ReportSource.AGENT,
        reported_at=reported_at,
        hook_order=None,
    )
    return report_view(report, NOW, LIMIT)


def test_the_view_holds_the_report() -> None:
    assert _view(SessionState.WAITING, timedelta(minutes=4)) == ReportView(
        state=SessionState.WAITING,
        line="Reading the plan",
        reported_at=NOW - timedelta(minutes=4),
        source=ReportSource.AGENT,
        silent=False,
    )


@pytest.mark.parametrize(
    ("state", "seconds", "silent"),
    [
        (SessionState.WORKING, LIMIT, False),
        (SessionState.WORKING, LIMIT + 1, True),
        (SessionState.WAITING, LIMIT * 100, False),
        (SessionState.IDLE, LIMIT * 100, False),
    ],
)
def test_only_working_past_the_limit_is_silent(
    state: SessionState, seconds: int, silent: bool
) -> None:
    assert _view(state, timedelta(seconds=seconds)).silent is silent
