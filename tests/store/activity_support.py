"""A store with every activity event, and rows at random times, each with the lines the
list should give for it (slice 384).

The expected lines are written from the design's D1 and D3, never read back through the
code under test.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from amoeba.store.activity import ACTIVITY_SCAN_LIMIT, ActivityPage, read_activity
from amoeba.store.activity_lines import ActivityLine
from amoeba.store.activity_position import ActivityKey, ActivityPosition
from amoeba.store.answers import record_resume
from amoeba.store.releases import add_version
from amoeba.store.row_values import encode_timestamp
from amoeba.store.sql_activity_sources import SOURCES
from amoeba.store.store import Store
from amoeba.store.vocabulary import (
    KIND_OF_EVENT,
    ActivityEvent,
    ActivityKind,
    ResumeOutcome,
    WakeOutcome,
)
from amoeba.store.wakes import finish_wake
from store.activity_rows import (
    WakeTimes,
    amoeba_answers,
    as_key,
    ask,
    commit_of,
    dismiss,
    end_request,
    give,
    key_of,
    note,
    pm_answers,
    report_release,
    report_session,
    say,
    send,
    start_wake,
)
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    DESKTOP,
    GONE,
    HEIR,
    LOCAL,
    OLD,
    ONE,
    PROGRAMS_OF,
    TWO,
    at,
    build_world,
    remove_old_machine,
    write_on,
)

EVERYONE: Final = frozenset(PROGRAMS_OF)
BOTH_PROGRAMS: Final = frozenset({ALPHA, BETA})
NOBODY: Final[frozenset[str]] = frozenset()


#: What tells two lines apart: the event, its record and its time.
type Identity = tuple[ActivityEvent, ActivityKey, str]


@dataclass(frozen=True)
class ExpectedLine:
    """One line the list should give, and every filter value that should keep it."""

    event: ActivityEvent
    key: ActivityKey
    #: The time as the store writes it.
    at: str
    members: frozenset[str]
    programs: frozenset[str]
    machine: str | None = None

    @property
    def identity(self) -> Identity:
        return (self.event, self.key, self.at)


def line(
    event: ActivityEvent,
    key: ActivityKey,
    moment: datetime,
    members: Iterable[str],
    programs: Iterable[str],
    machine: str | None = None,
) -> ExpectedLine:
    return ExpectedLine(
        event,
        key,
        encode_timestamp(moment),
        frozenset(members),
        frozenset(programs),
        machine,
    )


def in_order(lines: Iterable[ExpectedLine]) -> list[ExpectedLine]:
    """D2's order: newest first, then by event, then the highest key first."""
    given = list(lines)
    ordered: list[ExpectedLine] = []
    for event in ActivityEvent:
        of_event = [each for each in given if each.event is event]
        ordered += sorted(of_event, key=lambda each: each.key, reverse=True)
    # A sort keeps the order of what is equal, also when it is reversed.
    return sorted(ordered, key=lambda each: each.at, reverse=True)


def plain_filter(
    lines: Iterable[ExpectedLine],
    *,
    kind: ActivityKind | None = None,
    program: str | None = None,
    member: str | None = None,
    machine: str | None = None,
) -> list[ExpectedLine]:
    """The lines D3 keeps, in the order given."""
    return [
        each
        for each in lines
        if (kind is None or KIND_OF_EVENT[each.event] is kind)
        and (program is None or program in each.programs)
        and (member is None or member in each.members)
        and (machine is None or machine == each.machine)
    ]


def seed_every_event(store: Store) -> list[ExpectedLine]:
    """The world, and rows that give every event; the lines, in D2's order.

    At minute 3 a note, a standing answer and a release share one time.
    """
    build_world(store)
    answered, declined, dismissed = key_of(1), key_of(2), key_of(3)
    with store.write() as transaction:
        send(transaction, "ask-1", BOTH, TWO, at(1))
        send(transaction, "ask-2", ONE, GONE, at(2))
        note(transaction, "note-1", ONE, at(3), member=BOTH, delivered=[BOTH])
        everywhere = give(transaction, "Prefer the smaller change", at(3))
        versioned = report_release(transaction, GONE, 1, at(3), version="v1")
        note(transaction, "release:4f0c", BOTH, at(4), program=ALPHA, delivered=[ONE])
        end_request(transaction, "ask-1", at(5))
        ask(transaction, answered, ONE, at(6))
        automatic = amoeba_answers(transaction, answered, at(7))
        record_resume(
            transaction,
            automatic,
            ResumeOutcome.RESUMED,
            detail=None,
            log=None,
            at=at(7),
            claim_id=None,
        )
        ask(transaction, declined, TWO, at(8))
        by_pm = pm_answers(transaction, declined, at(9))
        ask(transaction, dismissed, BOTH, at(10))
        dismiss(transaction, dismissed, at(11))
        in_alpha = give(transaction, "Use tabs", at(12), program=ALPHA)
        for_gone = give(transaction, "Keep the flag", at(13), member=GONE)
        later = report_release(transaction, ONE, 2, at(14))
        add_version(transaction, ONE, commit_of(2), "v2", "change 2", ("cli",), at(20))
        said_here = say(transaction, "entry-1", at(21))
        said_nowhere = say(transaction, "entry-2", at(22), project=None)
    with write_on(store, DESKTOP) as transaction:
        start_wake(transaction, "wake-1", BOTH, WakeTimes(at(15), at(75)))
        finish_wake(transaction, "wake-1", WakeOutcome.EXITED, 0, None, at(16))
        report = report_session(transaction, "s-1", TWO, at(17), "conversation-1")
        said_there = say(transaction, "entry-3", at(23))
    with write_on(store, OLD) as transaction:
        start_wake(transaction, "wake-2", TWO, WakeTimes(at(18), at(78)))
        old_report = report_session(transaction, "s-2", HEIR, at(19))
        said_on_old = say(transaction, "entry-4", at(24))
    remove_old_machine(store, at(25))

    event = ActivityEvent
    return [
        line(event.USER_SAID, said_on_old, at(24), NOBODY, NOBODY, OLD),
        line(event.USER_SAID, said_there, at(23), [TWO], [BETA], DESKTOP),
        line(event.USER_SAID, said_nowhere, at(22), NOBODY, NOBODY, LOCAL),
        line(event.USER_SAID, said_here, at(21), [ONE], [ALPHA], LOCAL),
        line(event.RELEASE_VERSIONED, later, at(20), [ONE], [ALPHA]),
        line(event.SESSION_REPORTED, old_report, at(19), [HEIR], [BETA], OLD),
        line(event.WAKE_STARTED, "wake-2", at(18), [TWO], [BETA]),
        line(event.SESSION_REPORTED, report, at(17), [TWO], [BETA], DESKTOP),
        line(event.WAKE_STARTED, "wake-1", at(15), [BOTH], BOTH_PROGRAMS, DESKTOP),
        line(event.RELEASE_REPORTED, later, at(14), [ONE], [ALPHA]),
        line(event.STANDING_GIVEN, for_gone, at(13), [GONE], [ALPHA]),
        line(event.STANDING_GIVEN, in_alpha, at(12), [BOTH, ONE, GONE], [ALPHA]),
        line(event.QUESTION_CLOSED, as_key(dismissed), at(11), [BOTH], BOTH_PROGRAMS),
        line(event.QUESTION_ASKED, as_key(dismissed), at(10), [BOTH], BOTH_PROGRAMS),
        line(event.PM_ANSWERED, by_pm, at(9), [TWO], [BETA]),
        line(event.QUESTION_ASKED, as_key(declined), at(8), [TWO], [BETA]),
        line(event.AMOEBA_ANSWERED, automatic, at(7), [ONE], [ALPHA]),
        line(event.REQUEST_ENDED, "ask-1", at(5), [BOTH, TWO], BOTH_PROGRAMS),
        line(event.NOTE_SENT, "release:4f0c", at(4), [BOTH, ONE], BOTH_PROGRAMS),
        line(event.NOTE_SENT, "note-1", at(3), [ONE, BOTH], BOTH_PROGRAMS),
        line(event.STANDING_GIVEN, everywhere, at(3), EVERYONE, BOTH_PROGRAMS),
        line(event.RELEASE_REPORTED, versioned, at(3), [GONE], [ALPHA]),
        line(event.REQUEST_SENT, "ask-2", at(2), [ONE, GONE], [ALPHA]),
        line(event.REQUEST_SENT, "ask-1", at(1), [BOTH, TWO], BOTH_PROGRAMS),
    ]


def with_a_source(lines: Iterable[ExpectedLine]) -> list[ExpectedLine]:
    """The lines whose event has a source yet; goes when the last one does (3.7)."""
    events = {source.event for source in SOURCES}
    return [each for each in lines if each.event in events]


def identities(lines: Iterable[ActivityLine]) -> list[Identity]:
    return [(each.event, each.position.key, each.position.at) for each in lines]


def expected(lines: Iterable[ExpectedLine]) -> list[Identity]:
    return [each.identity for each in lines]


def read_page(
    store: Store,
    before: ActivityPosition | None = None,
    *,
    page_size: int = 50,
    scan_limit: int = ACTIVITY_SCAN_LIMIT,
) -> ActivityPage:
    with store.read() as transaction:
        return read_activity(
            transaction, before=before, page_size=page_size, scan_limit=scan_limit
        )


def read_to_the_end(
    store: Store,
    *,
    page_size: int = 50,
    scan_limit: int = ACTIVITY_SCAN_LIMIT,
    between: Callable[[], object] = lambda: None,
) -> list[ActivityPage]:
    """Every page, with ``between`` called before each one but the first."""
    pages = [read_page(store, page_size=page_size, scan_limit=scan_limit)]
    while (before := pages[-1].next) is not None:
        between()
        pages.append(
            read_page(store, before, page_size=page_size, scan_limit=scan_limit)
        )
    return pages


def lines_of(pages: Iterable[ActivityPage]) -> list[Identity]:
    return [each for page in pages for each in identities(page.lines)]
