"""The longest a machine's report can take is under the shortest interval between two
(slice 383, D6), so one report always ends before the next is due. The rules are read
and sent beside the runs, and take less (slice 385, D3)."""

from __future__ import annotations

from amoeba.config.user_config import MACHINE_REPORT_SECONDS_MIN
from amoeba.operations.resume_timing import RUN_POLL_TIMEOUT_SECONDS
from amoeba.operations.rules_gather import RULES_READ_SECONDS
from amoeba.operations.run_lookups import RUNS_GATHER_SECONDS
from amoeba.upstream.context_forge.project_of import CF_GET_TIMEOUT_SECONDS
from amoeba.wire.times import CALL_BOUND_SECONDS

#: The figure the design gives (383 D6); a changed constant changes both.
DESIGN_FIGURE_SECONDS = 176
#: The figure for the rules (385 D3).
RULES_DESIGN_FIGURE_SECONDS = 146


def report_bound_seconds() -> float:
    """What the runs part of ``amoeba report-machine`` waits on, in order: the listing
    and the ``open_runs`` call, which overlap; the lookups, the last of them started
    just before their shared time ran out; and the ``machine_report`` call."""
    return (
        max(RUN_POLL_TIMEOUT_SECONDS, CALL_BOUND_SECONDS)
        + RUNS_GATHER_SECONDS
        + CF_GET_TIMEOUT_SECONDS
        + CALL_BOUND_SECONDS
    )


def rules_bound_seconds() -> float:
    """What the rules part waits on, in order: the ``rules_to_read`` call, the reading
    of every checkout, and the ``machine_rules`` call."""
    return CALL_BOUND_SECONDS + RULES_READ_SECONDS + CALL_BOUND_SECONDS


def test_a_report_ends_before_the_next_can_be_due() -> None:
    assert report_bound_seconds() == DESIGN_FIGURE_SECONDS
    assert report_bound_seconds() < MACHINE_REPORT_SECONDS_MIN


def test_the_rules_beside_the_runs_do_not_make_a_report_longer() -> None:
    assert rules_bound_seconds() == RULES_DESIGN_FIGURE_SECONDS
    assert rules_bound_seconds() < report_bound_seconds()
    assert rules_bound_seconds() < MACHINE_REPORT_SECONDS_MIN
