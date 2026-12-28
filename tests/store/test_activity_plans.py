"""Every activity source searches its own index and sorts nothing (384 D2).

A later migration that rebuilds one of these tables and forgets an index fails here.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator

import pytest

from amoeba.store.migrations import migrate
from amoeba.store.sql_activity import (
    PositionForm,
    Source,
    bound_statement,
    rows_statement,
)
from amoeba.store.sql_activity_sources import SOURCES
from amoeba.store.vocabulary import ActivityEvent


@pytest.fixture
def connection() -> Iterator[sqlite3.Connection]:
    opened = sqlite3.connect(":memory:", isolation_level=None)
    migrate(opened)
    yield opened
    opened.close()


#: What may follow the search: a join or a subquery that searches too.
ALLOWED_STEPS = ("SEARCH ", "CORRELATED SCALAR SUBQUERY", "SCALAR SUBQUERY")
#: With a member and a program given, SQLite 3.53 looks up that one membership before
#: the rows: a single row by its whole key, and none means nothing else is read.
#: Older ones look it up for each row.
MEMBERSHIP_FIRST = (
    "SEARCH held EXISTS USING COVERING INDEX memberships_by_program "
    "(program_id=? AND member_id=?)"
)


def _filters(source: Source) -> list[list[str]]:
    """No filter, each one the source takes, and all of them together."""
    given = (
        source.member_clause,
        source.program_clause,
        source.machine_clause,
        source.unread_clause,
    )
    clauses = [clause for clause in given if clause is not None]
    return [[], *([clause] for clause in clauses), clauses]


def _statements(source: Source) -> list[str]:
    bounds = [bound_statement(source, form) for form in PositionForm]
    return bounds + [
        rows_statement(source, form, filters)
        for form in PositionForm
        for filters in _filters(source)
    ]


def _plan(connection: sqlite3.Connection, statement: str) -> list[str]:
    parameters = ["1"] * statement.count("?")
    rows = connection.execute(f"EXPLAIN QUERY PLAN {statement}", parameters)
    return [str(row[3]) for row in rows]


@pytest.mark.parametrize("source", SOURCES, ids=lambda source: str(source.event))
def test_a_source_searches_its_index(
    connection: sqlite3.Connection, source: Source
) -> None:
    for statement in _statements(source):
        steps = _plan(connection, statement)
        if steps[0] == MEMBERSHIP_FIRST:
            del steps[0]
        first, *others = steps

        assert first.startswith("SEARCH r USING")
        assert f"INDEX {source.index} (" in first
        # Bounded at both ends: from the position down to the oldest time looked at.
        assert f"({source.time.removeprefix('r.')}>? AND " in first
        for step in others:
            assert step.startswith(ALLOWED_STEPS), step
            assert "AUTOMATIC" not in step


#: The indexes of ``023`` and the cases': each is named by a source, one way or
#: another.
NEEDED = (
    "messages_sent",
    "messages_ended",
    "questions_asked",
    "questions_closed",
    "answers_recorded",
    "answers_of_question",
    "releases_reported",
    "releases_versioned",
    "standing_answers_given",
    "wakes_started_order",
    "said_records_written",
    "session_reports_conversation",
    "cases_opened",
    "cases_closed",
)


@pytest.mark.parametrize("index", NEEDED)
def test_a_missing_index_fails_the_read(
    connection: sqlite3.Connection, index: str
) -> None:
    connection.execute(f"DROP INDEX {index}")

    with pytest.raises(sqlite3.OperationalError, match="no such index"):
        for source in SOURCES:
            for statement in _statements(source):
                _plan(connection, statement)


def test_a_messages_session_is_found_by_its_id(connection: sqlite3.Connection) -> None:
    """Whether it is live is looked up for each line, never by reading the table."""
    of_messages = [source for source in SOURCES if source.facts_take_heartbeat]
    assert [source.event for source in of_messages] == [
        ActivityEvent.MESSAGE_SENT,
        ActivityEvent.MESSAGE_ENDED,
    ]
    for source in of_messages:
        plan = _plan(connection, rows_statement(source, PositionForm.AFTER))
        assert any(step.startswith("SEARCH sessions ") for step in plan), plan


def test_every_event_has_one_source_in_the_events_order() -> None:
    assert [source.event for source in SOURCES] == list(ActivityEvent)
