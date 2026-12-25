"""``session``: which session, its reports and its words (slice 382, D1, D2, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.decision_support import CORE, LINT, NAMES
from store.question_support import NOW

from amoeba.operations.list_sessions import list_sessions
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.operations.session_models import (
    SESSION_LIST_LIMIT,
    SHORT_SESSION_ID_CHARS,
    EndedSession,
    SessionOutcome,
    SessionRejection,
)
from amoeba.operations.session_view import session
from amoeba.store.programs import remove_member
from amoeba.store.store import Store
from amoeba.wire.times import DOOR_VERSION
from operations.session_page_rig import (
    CONFIG,
    ONE,
    ONES_TWIN,
    TWO,
    lines_on,
    page,
    report,
    say,
    seeded_store,
    tick,
    words_on,
)

SLEPT = CONFIG.session_stale_seconds + 1
SHORT = ONE[:SHORT_SESSION_ID_CHARS]


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with seeded_store(tmp_path) as opened:
        yield opened


# --- which session ------------------------------------------------------------------


@pytest.mark.parametrize("asked", [TWO, TWO[:SHORT_SESSION_ID_CHARS], TWO[:-1]])
def test_a_running_session_is_shown_with_its_row_of_the_list(
    store: Store, asked: str
) -> None:
    tick(store, ONE)
    tick(store, TWO, member_id=LINT)
    report(store, session_id=TWO, member_id=LINT)

    result = page(store, asked)

    listed = list_sessions(store, CONFIG, lambda: NOW, DOOR_VERSION).sessions
    assert result.outcome is SessionOutcome.SHOWN
    assert result.session == next(row for row in listed if row.session_id == TWO)
    assert result.hub_door_version == DOOR_VERSION
    assert (result.ended, result.rejection, result.problems) == (None, None, ())


def test_a_short_id_of_two_running_sessions_is_ambiguous(store: Store) -> None:
    tick(store, ONE)
    tick(store, ONES_TWIN)

    result = page(store, SHORT)

    assert result.outcome is SessionOutcome.REJECTED
    assert result.rejection is SessionRejection.AMBIGUOUS_SESSION
    assert SHORT in result.problems[0]
    assert result.hub_door_version == DOOR_VERSION
    assert page(store, ONE).outcome is SessionOutcome.SHOWN


@pytest.mark.parametrize("asked", [ONE, SHORT])
def test_an_unknown_session_is_no_such_session(store: Store, asked: str) -> None:
    result = page(store, asked)

    assert result.rejection is SessionRejection.NO_SUCH_SESSION
    assert asked in result.problems[0]


@pytest.mark.parametrize(
    "asked", [ONE[: SHORT_SESSION_ID_CHARS - 1], ONE + "1", "AAAAAAAA", "%aaaaaaa", ""]
)
def test_what_is_no_id_is_malformed(store: Store, asked: str) -> None:
    result = page(store, asked)

    assert result.rejection is SessionRejection.MALFORMED
    assert result.problems


@pytest.mark.parametrize("document", [{}, {"session": ONE, "more": 1}, "x", None])
def test_a_document_of_another_shape_is_malformed(
    store: Store, document: object
) -> None:
    result = session(store, document, CONFIG, lambda: NOW, DOOR_VERSION)

    assert result.rejection is SessionRejection.MALFORMED


def test_a_session_that_stops_beating_ends_and_returns(store: Store) -> None:
    tick(store, beat_ago=SLEPT)
    report(store, "Before the sleep", conversation="talk")
    say(store, "talk", "go on")

    asleep = page(store)
    by_short_id = page(store, SHORT)
    tick(store)
    awake = page(store)

    assert asleep.outcome is SessionOutcome.ENDED
    assert asleep.session is None
    assert asleep.ended == EndedSession(
        session_id=ONE,
        member_id=CORE,
        member_name=NAMES[CORE],
        machine="local",
        last_reported_at=NOW,
    )
    assert lines_on(asleep) == ["Before the sleep"]
    assert words_on(asleep) == ["go on"]
    assert by_short_id.rejection is SessionRejection.NO_SUCH_SESSION
    assert awake.outcome is SessionOutcome.SHOWN


def test_a_removed_members_live_session_has_ended(store: Store) -> None:
    tick(store)
    report(store)
    with store.write() as transaction:
        remove_member(transaction, CORE, NOW)

    result = page(store)

    assert result.outcome is SessionOutcome.ENDED
    assert result.ended is not None
    assert result.ended.member_name == NAMES[CORE]


# --- reports and words --------------------------------------------------------------


def test_the_words_from_before_and_after_a_clear_are_shown(store: Store) -> None:
    tick(store)
    say(store, "before", "first")
    report(store, conversation="before")
    # More reports than are shown, so only a kept one still names the first.
    report(store, conversation="after", times=SESSION_LIST_LIMIT + 5)
    say(store, "after", "second")
    say(store, "another", "not this session's")

    result = page(store)

    assert words_on(result) == ["second", "first"]
    assert result.reports_more is True


def test_a_word_from_before_the_first_tick_is_shown(store: Store) -> None:
    say(store, "talk", "the prompt that started it")
    tick(store)
    assert words_on(page(store)) == []

    report(store, conversation="talk")

    assert words_on(page(store)) == ["the prompt that started it"]


def test_a_resumed_conversations_words_are_on_the_new_sessions_page(
    store: Store,
) -> None:
    tick(store, ONE, beat_ago=SLEPT)
    report(store, session_id=ONE, conversation="talk")
    say(store, "talk", "earlier")

    tick(store, TWO)
    report(store, session_id=TWO, conversation="talk")

    assert words_on(page(store, TWO)) == ["earlier"]


def test_reports_made_by_the_tool_alone_tie_no_words(store: Store) -> None:
    tick(store)
    say(store, "talk", "unseen")
    report(store, "From the agent")

    result = page(store)

    assert lines_on(result) == ["From the agent"]
    assert result.words == ()
    assert result.said_notice is None


def test_two_sessions_in_one_checkout_have_their_own_reports_and_words(
    store: Store,
) -> None:
    for session_id, name in ((ONE, "one"), (ONES_TWIN, "twin")):
        tick(store, session_id)
        report(store, f"{name}'s line", session_id=session_id, conversation=name)
        say(store, name, f"{name}'s words")

    first, second = page(store, ONE), page(store, ONES_TWIN)

    assert (lines_on(first), words_on(first)) == (["one's line"], ["one's words"])
    assert (lines_on(second), words_on(second)) == (["twin's line"], ["twin's words"])


@pytest.mark.parametrize("extra", [0, 1])
def test_each_list_is_cut_and_says_there_are_more(store: Store, extra: int) -> None:
    count = SESSION_LIST_LIMIT + extra
    tick(store)
    report(store, conversation="talk", times=count)
    say(store, "talk", *(f"word {number}" for number in range(count)))

    result = page(store)

    assert len(result.reports) == len(result.words) == SESSION_LIST_LIMIT
    assert result.reports_more is result.words_more is bool(extra)
    assert result.words[0].text == f"word {count - 1}"


def test_an_expired_word_is_neither_shown_nor_counted(store: Store) -> None:
    tick(store)
    report(store, conversation="talk")
    say(store, "talk", "gone", expires_in_days=0)
    say(store, "talk", *(f"word {number}" for number in range(SESSION_LIST_LIMIT)))

    result = page(store)

    assert "gone" not in words_on(result)
    assert result.words_more is False


def test_each_notice_is_beside_what_it_is_about(store: Store) -> None:
    tick(store)
    report(store, None, conversation="talk")
    without_text = page(store)
    say(store, "talk", "go")
    with_words = page(store)
    report(store, "A line")
    with_both = page(store)

    assert (without_text.notice, without_text.said_notice) == (None, None)
    assert (with_words.notice, with_words.said_notice) == (None, SAID_NOTICE)
    assert (with_both.notice, with_both.said_notice) == (
        QUOTED_DATA_NOTICE,
        SAID_NOTICE,
    )
