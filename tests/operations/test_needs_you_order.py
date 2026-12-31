"""The order of ``needs_you`` (slice 324, D1): the same from every reader."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from itertools import permutations, product
from pathlib import Path

import pytest
from store.case_support import case_order
from store.mandate_support import another, given, held
from store.question_support import MEMBER_ID, NOW

from amoeba.cli.render.needs_you import render_needs_you
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouRun,
    Stalls,
)
from amoeba.operations.needs_you_order import in_order
from amoeba.operations.status_needs_you import read_scoped_needs
from amoeba.store.case_orders import CaseOrder, encode_orders
from amoeba.store.case_values import CaseNeeds, CaseReason
from amoeba.store.vocabulary import SessionState
from amoeba.wire.times import DOOR_VERSION
from operations.needs_you_rig import (
    CASE_WAITS,
    asks,
    has_checkout,
    paused_run,
    reports,
    result_in,
    session_says,
    wait_on_pm,
)
from operations.work_support import CONFIG, Rig, key_n, open_rig


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _entry(
    part: NeedsYouPart,
    stalls: Stalls,
    since: datetime | None = NOW,
    run_id: str = "run-1",
) -> NeedsYouEntry:
    return NeedsYouEntry(
        kind=NeedsYouKind.PAUSED_RUN,
        part=part,
        stalls=stalls,
        since=since,
        member=None,
        programs=(),
        machine="local",
        text=None,
        commands=(),
        run_on=None,
        run=NeedsYouRun(run_id=run_id, paused_at=None, directory=None),
    )


def test_every_pair_of_parts_and_of_stalls_is_in_order() -> None:
    # The later in the order, the older: time never moves one past its part or stall.
    places = list(product(NeedsYouPart, Stalls))
    expected = tuple(
        _entry(part, stalls, NOW - timedelta(hours=at))
        for at, (part, stalls) in enumerate(places)
    )

    assert in_order(reversed(expected)) == expected
    for one, other in permutations(expected, 2):
        first = one if expected.index(one) < expected.index(other) else other
        assert in_order((one, other))[0] == first


def test_within_a_stall_the_oldest_is_first_then_by_id() -> None:
    def entry(since: datetime | None, run_id: str) -> NeedsYouEntry:
        return _entry(NeedsYouPart.DECIDE, Stalls.RUN, since, run_id)

    expected = (
        entry(NOW, "run-9"),
        entry(NOW + timedelta(minutes=1), "run-1"),
        entry(NOW + timedelta(minutes=1), "run-2"),
        entry(None, "run-0"),
    )

    assert in_order(reversed(expected)) == expected


def _withheld(action: str) -> str:
    return encode_orders(
        (CaseOrder(action, "version 0.9.0", None, None, None, "no words allow it"),)
    )


def _seed_each_part(rig: Rig) -> list[tuple[NeedsYouKind, int | None]]:
    """Entries of every part and stall; each kind and case number, as it is listed."""
    has_checkout(rig, rig.beta)
    ended = asks(rig, "ended", needs=CaseNeeds.DECISION.value)
    by_hand = asks(rig, "ended-2", needs=CaseNeeds.BY_HAND.value)
    ready = asks(rig, "ended-3", needs=CaseNeeds.RELEASE.value)
    withheld = asks(
        rig,
        "ended-4",
        reason=CaseReason.NO_GRANT.value,
        decision="Release 0.9.0.",
        orders=_withheld("release"),
    )
    asks(rig, "quiet", needs=CaseNeeds.NOTHING.value)
    rig.advance(timedelta(minutes=5))
    session_says(rig, "a" * 32, SessionState.WAITING, conversation="quiet")
    stopped = _carrying_on_has_stopped(rig)
    live = asks(rig, "live", needs=CaseNeeds.DECISION.value)
    session_says(rig, "b" * 32, SessionState.WAITING, conversation="live")
    wait_on_pm(rig, key_n(1), at=rig.now)
    reports(rig, rig.beta, paused_run("run-9"))
    return [
        (NeedsYouKind.QUESTION, None),
        (NeedsYouKind.CASE, stopped),
        (NeedsYouKind.CASE, live),
        (NeedsYouKind.CASE, ended),
        (NeedsYouKind.CASE, ready),
        (NeedsYouKind.CASE, withheld),
        (NeedsYouKind.PAUSED_RUN, None),
        (NeedsYouKind.CASE, by_hand),
        (NeedsYouKind.SESSION, None),
    ]


def _carrying_on_has_stopped(rig: Rig) -> int:
    """A held mandate, older than what stalls a run; the number of its case."""
    terms = another(member_id=MEMBER_ID, conversation_id="carried", machine="local")
    closes_at = rig.now + CASE_WAITS
    with rig.store.write() as transaction:
        mandate = given(transaction, terms, now=NOW, closes_at=closes_at)
        return held(transaction, mandate, now=NOW, closes_at=closes_at)


def test_every_reader_gives_the_same_order(rig: Rig) -> None:
    expected = _seed_each_part(rig)

    result = result_in(rig)
    outside = read_scoped_needs(rig.store, CONFIG, rig.now, DOOR_VERSION, None)

    assert [
        (entry.kind, None if entry.case is None else entry.case.case)
        for entry in result.entries
    ] == expected
    assert outside.entries == result.entries
    text = render_needs_you(result, now=rig.now)
    places = [
        text.index(f"case {entry.case.case}\n")
        for entry in result.entries
        if entry.case is not None
    ]
    assert places == sorted(places)


def test_a_push_that_nothing_allows_is_a_choice_and_an_allowed_release_none(
    rig: Rig,
) -> None:
    asks(rig, reason=CaseReason.NO_GRANT.value, orders=_withheld("push_protected"))
    # Its release is allowed; another of its orders is not.
    allowed = encode_orders((case_order("release", said=3),))
    asks(rig, reason=CaseReason.NO_GRANT.value, orders=allowed)

    assert {entry.part for entry in result_in(rig).entries} == {NeedsYouPart.DECIDE}
