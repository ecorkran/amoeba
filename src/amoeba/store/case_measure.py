"""How many questions reached the user, and how many were settled without them (slice
324, D8).

A case counts in the period of 24 hours in which it opened, as it is now and by the rule
of ``store.cases.status_at``: a judgement past its time is the user's, whether or not
the sweep has recorded it. A wait that ran out changes nothing here, since a closed case
had reached them too. What Amoeba itself asked about a mandate (325) is not counted, and
only the cases that are still kept can be.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Final

from amoeba.store.case_values import CaseNeeds, CaseState
from amoeba.store.row_values import encode_timestamp, integer
from amoeba.store.sql_cases import FROM_AN_AGENT, IS_CLOSED, IS_FOR_PM, IS_JUDGING

if TYPE_CHECKING:
    from amoeba.store.store import Transaction

PERIOD: Final = timedelta(hours=24)
PERIODS: Final = 7

#: The question asks something, as far as its judge said.
_ASKS: Final = f"needs IS NOT '{CaseNeeds.NOTHING.value}'"
#: The case is the user's, or was. Parameter: the time.
_REACHED: Final = (
    f"({IS_FOR_PM} OR {IS_CLOSED} OR ({IS_JUDGING} AND judge_by <= ?)) AND {_ASKS}"
)
#: One row for each period, in the order given, one with no case included. A case that
#: opened at the very end of a period is in it. Parameters: the time; the periods, as a
#: JSON list of pairs of times.
SELECT_MEASURE: Final = (
    f"SELECT COUNT(CASE WHEN {_REACHED} THEN 1 END), "
    f"COUNT(CASE WHEN took_recommendation = 1 AND {_ASKS} THEN 1 END), "
    f"COUNT(CASE WHEN state = '{CaseState.SETTLED.value}' THEN 1 END) "
    "FROM json_each(?) AS period LEFT JOIN cases "
    "ON cases.opened_at > json_extract(period.value, '$[0]') "
    "AND cases.opened_at <= json_extract(period.value, '$[1]') "
    f"AND cases.{FROM_AN_AGENT} "
    "GROUP BY period.key ORDER BY period.key"
)


@dataclass(frozen=True)
class CaseCounts:
    """The cases that opened after ``since`` and not after ``until``."""

    since: datetime
    until: datetime
    #: Became the user's, those that asked nothing left out.
    reached: int
    #: Of these, answered on the page with "Do this".
    took_recommendation: int
    #: Settled without the user, and still so.
    settled: int


def case_measure(transaction: Transaction, now: datetime) -> tuple[CaseCounts, ...]:
    """The counts of the last ``PERIODS`` periods, the newest first and ending now."""
    ends = [now - PERIOD * number for number in range(PERIODS + 1)]
    periods = [(since, until) for until, since in zip(ends, ends[1:], strict=False)]
    pairs = [[encode_timestamp(time) for time in period] for period in periods]
    rows = transaction.execute(
        SELECT_MEASURE, (encode_timestamp(now), json.dumps(pairs))
    ).fetchall()
    return tuple(
        CaseCounts(
            since=since,
            until=until,
            reached=integer(row[0], "cases that reached the user"),
            took_recommendation=integer(row[1], "cases answered as recommended"),
            settled=integer(row[2], "cases settled"),
        )
        for (since, until), row in zip(periods, rows, strict=True)
    )
