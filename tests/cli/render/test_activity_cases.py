"""The text of a case in ``activity`` (slice 320, UI Specifications)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from operations.activity_rig import ask_activity, world_store
from store.activity_cases import add_case, seed_cases
from store.activity_world import at
from store.case_support import look_up

from amoeba.cli.render.activity import render_activity
from amoeba.cli.render.case import (
    CLOSED_WORDS,
    NOT_JUDGED,
    REASON_WORDS,
    STATE_WORDS,
    reason_text,
)
from amoeba.look_ups.models import KEPT_ANSWER_MAX_CHARS, LookUp
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    CaseClosedReason,
    CaseReason,
    CaseState,
)
from amoeba.store.store import Store

MARKUP = "<b>bold</b> **stars** \x1b[2J\x07"


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


def _text(store: Store, **document: object) -> str:
    return render_activity(ask_activity(store, **document))


def _blocks(text: str) -> dict[str, list[str]]:
    """The list's lines by the time they start with, each with what is under it."""
    blocks: dict[str, list[str]] = {}
    at = ""
    for line in text.splitlines():
        if line.startswith("2026-12-20 1"):
            at = line[11:16]
            blocks[at] = [line[19:]]
        elif line.startswith("  ") and at:
            blocks[at].append(line.strip())
    return blocks


def test_a_line_says_what_became_of_the_case_in_words(world: Store) -> None:
    seed_cases(world)
    asked = "agent: Which one should I take?"

    assert _blocks(_text(world, kind="case")) == {
        "10:50": ["case opened · one · on local · being judged", asked, "case:1"],
        "10:51": [
            "Amoeba decided · two · on desktop · settled",
            asked,
            "Amoeba: Use the second.",
            "case:2",
        ],
        "10:52": [
            "case opened · both · on local · for you (Amoeba left it to you)",
            asked,
            "Amoeba: Only the PM can say.",
            "case:3",
        ],
        "10:53": [
            "case opened · on desktop · for you (not judged: no judgement came back)",
            asked,
            "case:4",
        ],
        "10:54": [
            "case opened · two · on desktop · for you "
            "(the agent did not act on the decision)",
            asked,
            "Amoeba: Take the first.",
            "case:5",
        ],
        "10:55": [
            "case opened · keeper · on old · closed (Amoeba left it to you)",
            asked,
            "case:6",
        ],
        "10:56": [
            "case opened · two · on desktop · closed "
            "(not judged: the model call failed)",
            asked,
            "Amoeba: the call ran out of time",
            "case:7",
        ],
        "11:00": [
            "case closed · keeper · on old · closed (you wrote in that session)",
            asked,
            "PM: Take the second.",
            "case:6",
        ],
        "11:01": [
            "case closed · two · on desktop · closed (it waited too long)",
            asked,
            "case:7",
        ],
    }


def test_every_state_and_reason_has_words_and_says_when_nothing_judged() -> None:
    assert set(STATE_WORDS) == set(CaseState)
    assert set(CLOSED_WORDS) == set(CaseClosedReason)
    assert set(REASON_WORDS) == set(CaseReason)
    for reason in CaseReason:
        text = reason_text(reason)
        assert text.endswith(REASON_WORDS[reason])
        assert text.startswith(NOT_JUDGED) is (reason in NOT_JUDGED_REASONS)


@pytest.mark.parametrize(
    ("reason", "shown"),
    [
        (CaseReason.NO_GRANT, "it orders something that no words of yours allow"),
        (CaseReason.UNCLEAR, "the check could not tell what the decision orders"),
        (CaseReason.CHECK_FAILED, "not judged: the check of the decision failed"),
    ],
)
def test_a_decision_that_was_not_given_says_why(reason: CaseReason, shown: str) -> None:
    assert reason_text(reason) == shown


def test_a_record_shows_each_thing_it_rests_on_in_a_block(world: Store) -> None:
    basis = (
        '[{"kind": "standing", "number": 4, "given_at": "2026-12-19T10:00:00Z", '
        '"text": "Always review.", "question": null}, '
        '{"kind": "said", "number": 9, "given_at": "2026-12-20T09:00:00Z", '
        '"text": "Yes", "question": "Shall I go on?"}]'
    )
    with world.write() as transaction:
        add_case(transaction, CaseState.SETTLED, at(1), based_on=basis)

    lines = _text(world, record="case:1").splitlines()

    assert lines.count("  based on:") == 2
    start = lines.index("  based on:")
    assert lines[start + 1 : start + 5] == [
        "    kind: standing",
        "    number: 4",
        "    given at: 2026-12-19 10:00 UTC",
        "    text: Always review.",
    ]
    assert "    question: Shall I go on?" in lines
    assert "  not judged: False" in lines


def test_markup_and_control_characters_are_shown_as_text(world: Store) -> None:
    with world.write() as transaction:
        add_case(transaction, CaseState.SETTLED, at(1), asked=MARKUP, decision=MARKUP)
    for text in (_text(world), _text(world, record="case:1")):
        assert "<b>bold</b> **stars** \\x1b[2J\\x07" in text
        assert "\x1b" not in text and "\x07" not in text


def _looked_at(store: Store, *look_ups: LookUp) -> list[str]:
    """The lines of a case's record from its look-ups on, but for what follows them."""
    with store.write() as transaction:
        add_case(
            transaction, CaseState.SETTLED, at(1), look_ups=encode_look_ups(look_ups)
        )
    lines = _text(store, record="case:1").splitlines()
    return lines[lines.index("  looked at:") + 1 : lines.index("  model: sonnet")]


def test_a_record_shows_each_look_up_by_its_number(world: Store) -> None:
    unknown = look_up(2, known=False).model_copy(
        update={"answer": "UNKNOWN: no answer.\nThis does not mean no.", "seconds": 8}
    )
    unfinished = look_up(3, known=False).model_copy(
        update={"answer": "", "seconds": None}
    )
    cut = look_up(10).model_copy(update={"cut": True})

    assert _looked_at(world, look_up(1), unknown, unfinished, cut) == [
        "    1  git_tags 0.9.0 (0.2 s)",
        "       v0.9.0 2026-11-19",
        "    2  git_tags 0.9.0 (unknown, 8.0 s)",
        "       UNKNOWN: no answer.",
        "       This does not mean no.",
        "    3  git_tags 0.9.0 (did not finish)",
        "    10 git_tags 0.9.0 (0.2 s, cut)",
        "       v0.9.0 2026-11-19",
    ]


def test_a_case_with_no_look_ups_has_no_line_for_them(world: Store) -> None:
    seed_cases(world)

    assert "look" not in _text(world, record="case:5")


def test_markup_and_control_characters_of_a_look_up_are_shown_as_text(
    world: Store,
) -> None:
    # Written out, these are longer than an answer may be when it is stored.
    long = MARKUP + "\x07" * (KEPT_ANSWER_MAX_CHARS - len(MARKUP))
    marked = look_up(1).model_copy(
        update={"arguments": {"name": MARKUP, "also": [MARKUP]}, "answer": long}
    )

    text = "\n".join(_looked_at(world, marked))

    assert text.count("<b>bold</b> **stars** \\x1b[2J\\x07") >= 2
    assert "\x1b" not in text and "\x07" not in text
