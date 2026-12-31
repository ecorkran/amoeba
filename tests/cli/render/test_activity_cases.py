"""The text of a case in ``activity`` (slice 320, UI Specifications)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from operations.activity_rig import ask_activity, world_store
from store.activity_cases import add_case, seed_cases
from store.activity_world import at
from store.case_support import case_order, look_up

from amoeba.cli.render.activity import render_activity
from amoeba.cli.render.case import (
    NOT_JUDGED,
    REASON_WORDS,
    STATE_WORDS,
    reason_text,
)
from amoeba.look_ups.models import KEPT_ANSWER_MAX_CHARS, LookUp
from amoeba.operations.answer_case import CLOSED_WORDS
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_orders import CaseOrder, OrderGrant, encode_orders
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    WITHHELD_REASONS,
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


def test_a_question_left_to_him_is_shown_with_what_it_needs(world: Store) -> None:
    with world.write() as transaction:
        add_case(
            transaction,
            CaseState.FOR_PM,
            at(1),
            needs="release",
            question=MARKUP,
            recommendation="Release 0.9.0.",
        )
        add_case(transaction, CaseState.FOR_PM, at(2))

    lines = _text(world, record="case:1").splitlines()

    assert "  needs: release" in lines
    assert "  question: <b>bold</b> **stars** \\x1b[2J\\x07" in lines
    assert "  recommendation: Release 0.9.0." in lines
    before = _text(world, record="case:2")
    assert "needs:" not in before and "recommendation" not in before


@pytest.mark.parametrize(
    ("columns", "shown"),
    [
        (
            {"closed_reason": "answered", "closed_via": "cli"},
            ["    answered from a terminal: Take it.", "    via: cli"],
        ),
        (
            {"closed_reason": "answered", "closed_via": "mcp"},
            ["    answered over MCP: Take it.", "    via: mcp"],
        ),
        (
            {"closed_reason": "dismissed", "closed_via": "page"},
            ["    reason given: Take it.", "    via: page"],
        ),
        (
            {
                "closed_reason": "answered",
                "closed_via": "page",
                "closed_said": 7,
                "took_recommendation": 1,
            },
            [
                "    said: 7",
                "    your words: Take it.",
                "    via: page",
                "    as recommended: yes",
            ],
        ),
        (
            {"closed_reason": "he_wrote", "closed_said": 7},
            ["    said: 7", "    your words: Take it."],
        ),
    ],
)
def test_what_closed_a_case_is_his_words_only_with_a_record(
    world: Store, columns: dict[str, Any], shown: list[str]
) -> None:
    with world.write() as transaction:
        add_case(
            transaction, CaseState.CLOSED, at(1), closed_words="Take it.", **columns
        )

    lines = _text(world, record="case:1").splitlines()

    start = lines.index("  closed:")
    assert lines[start + 3 :] == shown


@pytest.mark.parametrize(
    ("reason", "speaker"), [("answered", "answer"), ("dismissed", "reason")]
)
def test_a_line_does_not_say_whose_an_answer_or_a_reason_is(
    world: Store, reason: str, speaker: str
) -> None:
    """324 D5: any program can answer from a terminal, and a line has no door."""
    with world.write() as transaction:
        add_case(
            transaction,
            CaseState.CLOSED,
            at(1),
            closed_reason=reason,
            closed_via="cli",
            closed_words="Take it.",
        )

    text = _text(world)

    assert f"{speaker}: Take it." in text and "PM: Take it." not in text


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


def _missing(on: str = "version 0.9.1", missing: str = "said 1 did") -> CaseOrder:
    return CaseOrder("release", on, None, None, None, missing)


def _ordered(store: Store, *orders: CaseOrder, **changed: object) -> list[str]:
    """The lines of a case's record from its decision to what it rests on."""
    values: dict[str, Any] = {
        "decision": "Go on.",
        "orders": encode_orders(orders),
        **changed,
    }
    state = CaseState.FOR_PM if "reason" in changed else CaseState.SETTLED
    with store.write() as transaction:
        add_case(transaction, state, at(1), **values)
    lines = _text(store, record="case:1").splitlines()
    start = next(
        at
        for at, line in enumerate(lines)
        if line.startswith(("  decision:", "  Amoeba recommends:"))
    )
    after = ("  decision no:", "  decided at:", "  check model:", "  model:")
    end = next(at for at, line in enumerate(lines) if line.startswith(after))
    return lines[start:end]


def test_a_withheld_decision_is_what_amoeba_recommends_with_its_orders(
    world: Store,
) -> None:
    lines = _ordered(
        world,
        _missing(missing="said 1 already carried a release, in case 1"),
        decision="Release 0.9.1.",
        reason=CaseReason.NO_GRANT,
        decision_no=None,
    )

    assert lines == [
        "  Amoeba recommends:  Release 0.9.1.",
        "  orders:",
        "    release: version 0.9.1",
        "       no words of yours allow it: "
        "said 1 already carried a release, in case 1",
    ]


def test_an_order_that_was_delivered_says_which_words_allow_it(world: Store) -> None:
    assert _ordered(world, case_order("release", said=1)) == [
        "  decision: Go on.",
        "  orders:",
        "    release: version 0.9.0",
        '       allowed by your words in said 1: "then release it"',
    ]


@pytest.mark.parametrize(
    ("grant", "shown"),
    [
        (
            OrderGrant("standing", 4, None, None, "push after a merge"),
            'allowed by standing answer 4: "push after a merge"',
        ),
        (
            OrderGrant("rule", None, "CLAUDE.md", "abc1234", "push after a merge"),
            'allowed by the rules file CLAUDE.md at abc1234: "push after a merge"',
        ),
    ],
)
def test_each_kind_of_grant_is_named(
    world: Store, grant: OrderGrant, shown: str
) -> None:
    order = CaseOrder("push", "the branch main", None, None, grant, None)

    assert _ordered(world, order)[-1].strip() == shown


def test_a_spend_shows_what_it_costs_and_the_most_that_is_allowed(world: Store) -> None:
    grant = OrderGrant("said", 1, None, None, "up to $1,200")
    spend = CaseOrder("spend", "the replay", 5.0, 1200.0, grant, None)

    assert "    spend: the replay ($5.00, at most $1,200.00)" in _ordered(world, spend)


@pytest.mark.parametrize("reason", sorted(WITHHELD_REASONS))
def test_a_withheld_decision_with_no_orders_has_no_heading_for_them(
    world: Store, reason: CaseReason
) -> None:
    assert _ordered(world, reason=reason, decision_no=None) == [
        "  Amoeba recommends:  Go on."
    ]


def test_control_characters_and_lines_of_an_order_are_shown_as_text(
    world: Store,
) -> None:
    hostile = f"{MARKUP}\norders:"
    grant = OrderGrant("said", 1, None, None, hostile)

    text = "\n".join(
        _ordered(
            world,
            _missing(on=hostile, missing=hostile),
            CaseOrder("push", "main", None, None, grant, None),
        )
    )

    assert text.count("<b>bold</b> **stars** \\x1b[2J\\x07 orders:") == 3
    assert "\x1b" not in text and "\x07" not in text
