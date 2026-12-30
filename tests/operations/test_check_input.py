"""What the check of a decision is shown (slice 323, D2)."""

from __future__ import annotations

from typing import Any

import pytest
from transcript_entries import (
    TEXT,
    dialog_answer,
    dialog_question,
    newest_first,
    pm_prompt,
)

from amoeba.operations.check_input import (
    WORDS_MAX_CHARS,
    CheckInput,
    TypedWords,
    check_input,
)
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from operations.check_support import NO_RULES, minute, record, shown, typed


def _input(lines: list[str], *records: Any) -> CheckInput:
    return check_input(lines, records, rules=NO_RULES, root=None)


def test_every_message_is_there_oldest_first_and_the_recorded_have_their_number() -> (
    None
):
    lines = newest_first(
        pm_prompt("first", "u1", minute(1)),
        TEXT,
        pm_prompt("second", "u2", minute(2)),
    )

    made = _input(lines, record(2, "second", "Here is the answer."))

    assert made.words == (
        TypedWords(None, minute(1), "first", None, cut=False),
        TypedWords(2, minute(2), "second", "Here is the answer.", cut=False),
    )
    assert not made.words_left_out
    assert made.records == (record(2, "second", "Here is the answer."),)


def test_a_dialog_answer_is_one_of_their_words() -> None:
    asked = [dialog_question("Which one?", ("A", "the first"), ("B", "the second"))]
    lines = newest_first(dialog_answer(asked, {"Which one?": "B"}, "u1", minute(1)))

    [words] = _input(lines).words

    assert "B" in words.text


@pytest.mark.parametrize("recorded", [True, False])
def test_a_message_longer_than_a_record_is_shown_whole(recorded: bool) -> None:
    kept = "x" * SAID_TEXT_MAX_CHARS
    cut = record(1, kept).model_copy(update={"text_cut": True})

    made = _input(typed(f"{kept} do not push"), *([cut] if recorded else []))

    assert [words.text for words in made.words] == [f"{kept} do not push"]
    assert not made.words_left_out
    assert made.records == ((cut,) if recorded else ())


@pytest.mark.parametrize("recorded", [True, False])
def test_a_very_long_message_shows_its_ends_and_hides_no_earlier_one(
    recorded: bool,
) -> None:
    whole = f"first{'x' * WORDS_MAX_CHARS}last"
    kept = record(2, whole[:SAID_TEXT_MAX_CHARS]).model_copy(update={"text_cut": True})

    made = _input(typed("stop here", whole), *([kept] if recorded else []))

    earlier, long = made.words
    assert earlier.text == "stop here"
    assert long.text.startswith("first") and long.text.endswith("last")
    assert long.cut and made.words_left_out


def test_a_message_far_back_is_there() -> None:
    made = _input(typed("stop here", *(f"note {n}" for n in range(25))))

    assert len(made.words) == 26
    assert made.words[0].text == "stop here"


@pytest.mark.parametrize("missing", ["uuid", "timestamp"])
def test_an_entry_with_no_id_or_time_counts_as_left_out(missing: str) -> None:
    entry = pm_prompt("hold", "u1", minute(1))
    del entry[missing]
    lines = newest_first(entry, pm_prompt("go on", "u2", minute(2)))

    made = _input(lines)

    assert [words.text for words in made.words] == ["go on"]
    assert made.words_left_out


def test_words_over_the_bound_lose_the_oldest_and_say_so() -> None:
    size = SAID_TEXT_MAX_CHARS
    whole = WORDS_MAX_CHARS // size
    texts = [str(number % 10) * size for number in range(whole)]

    assert not _input(typed(*texts)).words_left_out
    made = _input(typed("a", *texts))

    assert made.words_left_out
    assert [words.text for words in made.words] == texts


def test_the_agents_text_before_the_words_counts_for_the_bound() -> None:
    size = SAID_TEXT_MAX_CHARS
    count = WORDS_MAX_CHARS // (size + 2_000)

    fits = shown(*(["x" * size] * count), question="q" * 2_000)
    over = shown(*(["x" * size] * (count + 1)), question="q" * 2_000)

    assert not fits.words_left_out and len(fits.words) == count
    assert over.words_left_out and len(over.words) == count
