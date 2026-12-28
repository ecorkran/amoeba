"""The text of ``activity`` (slice 384)."""

from __future__ import annotations

from collections.abc import Iterator
from itertools import takewhile
from pathlib import Path

import pytest
from operations.activity_rig import ask_activity, empty_store, world_store
from pydantic import BaseModel
from store.activity_rows import TTL, amoeba_answers, ask, key_of, note, say, send
from store.activity_support import seed_every_event
from store.activity_world import BOTH, ONE, SAID_EXPIRES, TWO, at

from amoeba.cli.render.activity import (
    CUT_NOTE,
    NO_LINE_SO_FAR,
    NOTHING_TO_LIST,
    event_text,
    render_activity,
)
from amoeba.cli.render.style import Painter
from amoeba.cli.render.text import COLUMNS
from amoeba.operations.activity_models import (
    VIEW_OF_KIND,
    ActivityOutcome,
    ActivityRejection,
    ActivityResult,
)
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.store.messages import insert_request
from amoeba.store.store import Store
from amoeba.store.vocabulary import ActivityEvent

BODY = "\n".join(f"line {number}: " + "word " * 40 for number in range(20))


@pytest.fixture
def seeded(tmp_path: Path) -> Iterator[Store]:
    with empty_store(tmp_path) as opened:
        seed_every_event(opened)
        yield opened


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


def _text(store: Store, **document: object) -> str:
    return render_activity(ask_activity(store, **document))


def _block(text: str, words: str) -> list[str]:
    """The line of the list that says ``words``, with what is indented under it."""
    lines = text.splitlines()
    start = next(place for place, line in enumerate(lines) if f" · {words}" in line)
    under = takewhile(lambda line: line.startswith("  "), lines[start + 1 :])
    return [lines[start], *(line.strip() for line in under)]


def test_the_notices_come_first(seeded: Store) -> None:
    assert _text(seeded).startswith(f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}\n\n")


def test_a_line_says_what_happened_who_where_and_whose_words(seeded: Store) -> None:
    text = _text(seeded)

    assert _block(text, "request ended") == [
        "2026-12-20 10:05 · request ended · both to two · done",
        "agent: A subject",
        "agent: result of ask-1",
        "request:ask-1",
    ]
    assert _block(text, "note sent") == [
        "2026-12-20 10:04 · note sent · both to program alpha",
        "agent: note release:4f0c",
        "note:release:4f0c",
    ]
    assert _block(text, "wake started · both") == [
        "2026-12-20 10:15 · wake started · both · on desktop · exited (exit code 0)",
        "wake:wake-1",
    ]
    assert _block(text, "standing answer given · for program") == [
        "2026-12-20 10:12 · standing answer given · for program alpha · active",
        "PM: Use tabs",
        "standing:2",
    ]
    assert " · standing answer given · for everything · active" in text
    assert " · standing answer given · for keeper · active" in text


def test_the_words_of_amoeba_the_pm_and_an_agent_are_told_apart(seeded: Store) -> None:
    text = _text(seeded)
    asked = "agent: What is the file length limit?"

    assert _block(text, "Amoeba answered")[1:] == [
        asked,
        "Amoeba: Amoeba's answer to run-1",
        "amoeba_answer:1",
    ]
    assert _block(text, "PM answered")[1:3] == [asked, "PM: the PM's answer to run-2"]
    # They dismissed it, so the closing words are theirs.
    assert _block(text, "question closed")[1:3] == [asked, "PM: Not needed"]
    assert _block(text, "PM said · one")[1:3] == [
        "agent: Shall I go on?",
        "PM: Yes, go on",
    ]


def test_a_message_says_whose_each_text_is(seeded: Store) -> None:
    text = _text(seeded, kind="message")

    assert _block(text, "message sent · two · on desktop · open") == [
        "2026-12-20 10:30 · message sent · two · on desktop · open",
        "agent: now or Friday?",
        "PM: open",
        "message:user:5",
    ]
    assert _block(text, "message ended · two · on desktop · answered") == [
        "2026-12-20 10:40 · message ended · two · on desktop · answered",
        "PM: answered",
        "agent: Will do.",
        "message:user:7",
    ]
    cancelled = " · message ended · both · on local · cancelled (no longer needed)"
    assert cancelled in text


def test_every_event_has_words_of_its_own() -> None:
    words = [event_text(event).words for event in ActivityEvent]
    assert len(set(words)) == len(words)


def test_a_cut_text_says_where_it_is_whole(world: Store) -> None:
    with world.write() as transaction:
        note(transaction, "note-1", ONE, at(1), member=TWO, delivered=[TWO])
    assert CUT_NOTE not in _text(world)

    with world.write() as transaction:
        send(transaction, "ask-1", ONE, TWO, at(2), subject="long " * 50)
    text = _text(world)

    assert CUT_NOTE in text
    # The notice is the one line that is not cut to the width.
    after_notice = text.split("\n\n", 1)[1]
    assert all(len(line) <= COLUMNS for line in after_notice.splitlines())


def test_nothing_to_list_and_nothing_so_far() -> None:
    listed = ActivityOutcome.LISTED
    empty = ActivityResult(outcome=listed)
    position = "2026-12-20T10:00:00.000000+00:00,note_sent,release:4f0c"
    looking = ActivityResult(outcome=listed, next=position)

    assert render_activity(empty) == f"{NOTHING_TO_LIST}\n"
    text = render_activity(looking)
    assert text.startswith(f"{NO_LINE_SO_FAR}\n\n")
    assert "looked back to 2026-12-20 10:00 UTC" in text
    assert f"  --before {position}" in text.splitlines()


def test_unread_starts_with_the_count_and_the_command_when_it_is_safe(
    seeded: Store,
) -> None:
    head = "4 answers and cases are not marked read (marker at 0, cases marker at 0)\n"

    whole = _text(seeded, unread=True)
    assert f"\n\n{head}" in whole
    assert "  amoeba mark-read --through 2 --cases-through 2\n" in whole
    narrowed = _text(seeded, unread=True, program="alpha")
    assert head in narrowed
    assert "mark-read" not in narrowed


def test_one_unread_case_alone_names_its_marker_only() -> None:
    result = ActivityResult(
        outcome=ActivityOutcome.LISTED,
        marker=2,
        cases_marker=0,
        unread_count=1,
        cases_read_through=1,
    )

    text = render_activity(result)

    assert text.startswith(
        "1 answer or case is not marked read (marker at 2, cases marker at 0)\n"
    )
    assert "  amoeba mark-read --cases-through 1\n" in text


def test_a_record_shows_every_field_that_is_set(seeded: Store) -> None:
    kinds: set[str] = set()
    for line in ask_activity(seeded).lines:
        result = ask_activity(seeded, record=f"{line.kind}:{line.id}")
        assert result.record is not None
        view = getattr(result.record, VIEW_OF_KIND[line.kind])
        text = render_activity(result)
        kinds.add(line.kind)
        assert f"{line.kind}:{line.id}" in text
        if VIEW_OF_KIND[line.kind] == "said":
            assert view.text in text and view.question in text
            continue
        missing = [
            name
            for name in _fields_set(view)
            if f"  {name.replace('_', ' ')}:" not in text
        ]
        assert not missing, (line.kind, missing)
    assert kinds == set(VIEW_OF_KIND)


def _fields_set(view: BaseModel) -> list[str]:
    return [
        name
        for name in type(view).model_fields
        if getattr(view, name) not in (None, ())
    ]


def test_a_records_long_text_is_whole_and_wrapped(world: Store) -> None:
    with world.write() as transaction:
        insert_request(
            transaction,
            message_id="ask-1",
            from_member=ONE,
            to_member=TWO,
            parent_id=None,
            parent_depth=None,
            subject="A subject",
            body=BODY,
            ttl=TTL,
            now=at(1),
        )

    text = _text(world, record="request:ask-1")

    lines = text.splitlines()
    body = lines[lines.index("  body:") + 1 : lines.index("  state: expired")]
    assert " ".join(" ".join(body).split()) == " ".join(BODY.split())
    assert all(len(line) <= COLUMNS for line in body)


def test_the_words_a_message_names_are_shown_as_the_users(world: Store) -> None:
    with world.write() as transaction:
        number = say(transaction, "entry-1", at(0), expires_at=SAID_EXPIRES)
        insert_request(
            transaction,
            message_id="ask-1",
            from_member=ONE,
            to_member=TWO,
            parent_id=None,
            parent_depth=None,
            subject="A subject",
            body="A body.",
            ttl=TTL,
            now=at(1),
            said_id=number,
            said_entry_uuid="entry-1",
        )

    text = _text(world, record="request:ask-1")

    assert f"the user's own words, from record {number}" in text
    assert SAID_NOTICE in text


def test_an_answer_shows_what_it_rests_on(world: Store) -> None:
    with world.write() as transaction:
        ask(transaction, key_of(1), BOTH, at(1))
        amoeba_answers(transaction, key_of(1), at(2))

    lines = _text(world, record="amoeba_answer:1").splitlines()

    assert "    check verdict: yes" in lines
    assert "      source: CLAUDE.md" in lines


def test_a_rejection_is_its_code_and_problem() -> None:
    result = ActivityResult(
        outcome=ActivityOutcome.REJECTED,
        rejection=ActivityRejection.NO_SUCH_RECORD,
        problems=("nothing is kept as note:\x1b[2J",),
    )

    assert render_activity(result) == (
        "rejected: no_such_record: nothing is kept as note:\\x1b[2J\n"
    )


def test_a_rejection_says_the_whole_problem() -> None:
    problem = "no member has that name; " * 6 + "give its id"
    result = ActivityResult(
        outcome=ActivityOutcome.REJECTED,
        rejection=ActivityRejection.UNKNOWN_MEMBER,
        problems=(problem,),
    )

    assert render_activity(result) == f"rejected: unknown_member: {problem}\n"


def test_color_is_only_the_painters(seeded: Store) -> None:
    result = ask_activity(seeded)
    painted = render_activity(result, paint=Painter(enabled=True))

    assert "\x1b[1mrequest ended\x1b[0m" in painted
    assert "\x1b" not in render_activity(result)
