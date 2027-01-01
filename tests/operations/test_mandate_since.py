"""What the user wrote to a carrying session since the last look (slice 325, D8)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from transcript_entries import agent_said, newest_first, pm_mid_turn, pm_prompt

from amoeba.operations.check_input import TYPED_MESSAGE_MAX_CHARS
from amoeba.operations.mandate_since import words_since, wrote_since
from amoeba.operations.steps.models_mandates import CarriedMandate, WordsSeen
from amoeba.store.store import Store
from operations.mandate_rig import MandateRig
from operations.message_support import open_message_store

START = datetime(2026, 12, 31, 9, 0, tzinfo=UTC)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def carried(store: Store) -> CarriedMandate:
    """One whose last look saw the entry ``seen``."""
    rig = MandateRig(store)
    rig.beat()
    rig.given(rig.say("seen"))
    found = rig.look()
    assert found is not None
    assert found.read.entry == "seen"
    return found


def _typed(text: str, entry: str, minute: int) -> dict[str, Any]:
    return pm_prompt(text, entry, START + timedelta(minutes=minute))


SEEN = _typed("carry on", "seen", 1)
BEFORE = _typed("hello", "before", 0)


def test_only_what_came_after_the_last_look_is_new(carried: CarriedMandate) -> None:
    lines = newest_first(
        BEFORE,
        SEEN,
        agent_said("I start it.", "a1", START),
        # An entry names the one before it, which is not that entry.
        {**_typed("wait", "new-1", 2), "parentUuid": "seen"},
        pm_mid_turn("and then?", "new-2", START + timedelta(minutes=3)),
    )

    since = words_since(lines, carried)

    assert [(one.text, one.question, one.cut) for one in since.typed] == [
        ("wait", "I start it.", False),
        ("and then?", "I start it.", False),
    ]
    assert since.seen == WordsSeen(entry="new-2", page_said=carried.read.page_said)
    assert wrote_since(lines, "seen")
    assert not wrote_since(lines, "new-2")


def test_nothing_new_leaves_the_last_look_where_it_was(carried: CarriedMandate) -> None:
    since = words_since(newest_first(BEFORE, SEEN), carried)
    assert (since.typed, since.seen, since.unreadable) == ((), carried.read, False)


def test_all_is_new_when_the_entry_is_not_there(carried: CarriedMandate) -> None:
    since = words_since(newest_first(BEFORE), carried)
    assert [one.text for one in since.typed] == ["hello"]
    assert wrote_since(newest_first(BEFORE), None)


def test_what_is_not_all_there_is_marked(carried: CarriedMandate) -> None:
    """Then no "go on" counts (``mandate_words.since_in``)."""
    long = _typed("x" * (TYPED_MESSAGE_MAX_CHARS + 1), "long", 2)
    [cut] = words_since(newest_first(SEEN, long), carried).typed
    assert cut.cut

    many = [_typed("y" * 15_000, f"m{number}", number) for number in range(2, 8)]
    shown = words_since(newest_first(SEEN, *many), carried).typed
    assert len(shown) < len(many)
    assert [one.cut for one in shown] == [True, *[False] * (len(shown) - 1)]

    more = carried.model_copy(update={"page_words_left_out": True})
    [first] = words_since(newest_first(SEEN, _typed("ok", "new", 2)), more).typed
    assert first.cut


def test_an_entry_that_cannot_be_named_is_not_taken_for_none(
    carried: CarriedMandate,
) -> None:
    untimed = pm_prompt("stop", "untimed")
    alone = words_since(newest_first(SEEN, untimed), carried)
    assert (alone.typed, alone.unreadable) == ((), True)
    assert wrote_since(newest_first(SEEN, untimed), "seen")

    lines = newest_first(SEEN, untimed, _typed("go on", "new", 2))
    beside = words_since(lines, carried)
    assert ([one.cut for one in beside.typed], beside.unreadable) == ([True], False)
