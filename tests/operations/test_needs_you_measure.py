"""The measure of ``needs_you`` (slice 324, D8): what reached the user in each of the
last seven periods of 24 hours, and what was settled without them."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, cast

import pytest

from amoeba.operations.needs_you_models import NeedsYouPeriod
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_measure import PERIOD, PERIODS, SELECT_MEASURE
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.case_values import (
    MANDATE_REASONS,
    CaseClosedReason,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.row_values import encode_timestamp
from operations.needs_you_rig import CONVERSATION, asks, result_in
from operations.work_support import CONFIG, Rig, open_rig

INSTANT = timedelta(microseconds=1)
HOUR = timedelta(hours=1)
NONE = (0, 0, 0)
REACHED = (1, 0, 0)
TAKEN = (1, 1, 0)
SETTLED = (0, 0, 1)
SAID: dict[str, Any] = {"closed_said": 1, "closed_words": "teal"}
AT_THE_TERMINAL: dict[str, Any] = {
    "closed_via": "cli",
    "closed_words": "Use the second.",
}


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _periods(rig: Rig) -> list[tuple[int, int, int]]:
    """The three counts of each period, the newest first."""
    return [
        (each.reached, each.took_recommendation, each.settled)
        for each in result_in(rig).measure
    ]


def _opened(at: datetime) -> dict[str, Any]:
    return {"opened_at": encode_timestamp(at)}


def _closed(reason: CaseClosedReason, **columns: object) -> dict[str, Any]:
    return {"closed_reason": reason.value, **columns}


# --- the periods --------------------------------------------------------------------


def test_with_no_case_every_period_is_there_and_empty(rig: Rig) -> None:
    measure = result_in(rig).measure

    assert _periods(rig) == [NONE] * PERIODS
    assert measure[0] == NeedsYouPeriod(
        since=rig.now - PERIOD,
        until=rig.now,
        reached=0,
        took_recommendation=0,
        settled=0,
    )
    for newer, older in zip(measure, measure[1:], strict=False):
        assert older.until == newer.since
        assert older.until - older.since == PERIOD


@pytest.mark.parametrize("edge", range(1, PERIODS))
def test_a_case_counts_on_its_own_side_of_a_periods_edge(rig: Rig, edge: int) -> None:
    at = rig.now - edge * PERIOD
    asks(rig, **_opened(at + INSTANT))
    asks(rig, **_opened(at))
    asks(rig, CONVERSATION, CaseState.SETTLED, **_opened(at))

    expected: list[tuple[int, int, int]] = [NONE] * PERIODS
    expected[edge - 1] = REACHED
    expected[edge] = (1, 0, 1)
    assert _periods(rig) == expected


def test_the_newest_period_ends_now_and_the_oldest_leaves_out_what_is_before(
    rig: Rig,
) -> None:
    asks(rig, **_opened(rig.now))
    asks(rig, **_opened(rig.now + INSTANT))
    asks(rig, **_opened(rig.now - PERIODS * PERIOD + INSTANT))
    asks(rig, **_opened(rig.now - PERIODS * PERIOD))

    assert _periods(rig) == [REACHED, *[NONE] * (PERIODS - 2), REACHED]


def test_when_cases_are_kept_for_less_than_a_week_older_periods_count_the_kept(
    rig: Rig,
) -> None:
    kept_for = timedelta(days=3)
    for days in (1, 2, 4, 5):
        at = rig.now - timedelta(days=days) + HOUR
        times: dict[str, Any] = _opened(at)
        times["expires_at"] = encode_timestamp(at + kept_for)
        asks(rig, CONVERSATION, CaseState.SETTLED, decision_no=days, **times)
        if days == 5:  # one that still waits for the user is never deleted
            asks(rig, **times)
    with rig.store.write() as transaction:
        sweep_cases(transaction, rig.now, sweep_times(CONFIG))

    assert _periods(rig) == [SETTLED, SETTLED, NONE, NONE, REACHED, NONE, NONE]


# --- what each case counts as -------------------------------------------------------


@pytest.mark.parametrize("reason", sorted(set(CaseReason) - MANDATE_REASONS))
def test_a_case_that_is_the_users_reached_them_whatever_the_reason(
    rig: Rig, reason: CaseReason
) -> None:
    # A declined decision is among them: it was settled, and is so no longer.
    held: dict[str, Any] = {"decision": "Use the second.", "decision_no": 1}
    columns = held if reason is CaseReason.DECLINED else {}
    asks(rig, reason=reason.value, **columns)

    assert _periods(rig)[0] == REACHED


@pytest.mark.parametrize("reason", sorted(MANDATE_REASONS))
def test_what_amoeba_asks_about_a_mandate_is_not_counted(
    rig: Rig, reason: CaseReason
) -> None:
    asks(rig, reason=reason.value, entry_point="mandate", mandate_id=1)

    assert _periods(rig)[0] == NONE


@pytest.mark.parametrize("state", [CaseState.FOR_PM, CaseState.CLOSED])
@pytest.mark.parametrize("needs", [None, *CaseNeeds])
def test_a_case_that_asks_nothing_did_not_reach_them(
    rig: Rig, state: CaseState, needs: CaseNeeds | None
) -> None:
    asks(rig, state=state, needs=None if needs is None else needs.value)

    expected = NONE if needs is CaseNeeds.NOTHING else REACHED
    assert _periods(rig)[0] == expected


@pytest.mark.parametrize(
    ("closing", "counts"),
    [
        (_closed(CaseClosedReason.AGED), REACHED),
        (_closed(CaseClosedReason.HE_WROTE, **SAID), REACHED),
        (_closed(CaseClosedReason.HE_WROTE, closed_via="page", **SAID), REACHED),
        (_closed(CaseClosedReason.DISMISSED, closed_via="page"), REACHED),
        (_closed(CaseClosedReason.ANSWERED, closed_via="page", **SAID), REACHED),
        # A terminal's ``--recommended`` is not the user's press of "Do this".
        (_closed(CaseClosedReason.ANSWERED, **AT_THE_TERMINAL), REACHED),
        (
            _closed(
                CaseClosedReason.ANSWERED,
                closed_via="page",
                took_recommendation=1,
                **SAID,
            ),
            TAKEN,
        ),
    ],
)
def test_a_closed_case_reached_them_and_only_do_this_took_the_recommendation(
    rig: Rig, closing: dict[str, Any], counts: tuple[int, int, int]
) -> None:
    asks(rig, CONVERSATION, CaseState.CLOSED, **closing)

    assert _periods(rig)[0] == counts


@pytest.mark.parametrize(
    ("state", "judge_by", "counts"),
    [
        (CaseState.JUDGING, INSTANT, NONE),
        (CaseState.JUDGING, timedelta(0), REACHED),
        (CaseState.SETTLED, timedelta(0), SETTLED),
    ],
)
def test_a_judgement_reaches_them_when_its_time_has_passed(
    rig: Rig, state: CaseState, judge_by: timedelta, counts: tuple[int, int, int]
) -> None:
    asks(rig, CONVERSATION, state, judge_by=encode_timestamp(rig.now + judge_by))

    assert _periods(rig)[0] == counts


# --- the statement ------------------------------------------------------------------


def test_the_statement_searches_the_index_of_the_openings(rig: Rig) -> None:
    with rig.store.read() as transaction:
        rows = transaction.execute(
            f"EXPLAIN QUERY PLAN {SELECT_MEASURE}", ("x", "[]")
        ).fetchall()

    plan = " | ".join(cast("str", row[3]) for row in rows)
    assert "cases_opened (opened_at>? AND opened_at<?)" in plan, plan
    assert "SCAN cases" not in plan, plan
