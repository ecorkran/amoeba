"""What the agent is told a decision rests on (slice 323, D7)."""

from __future__ import annotations

from typing import Any

import pytest
from store.case_support import look_up

from amoeba.operations.grants import Order, Source
from amoeba.operations.guarded_actions import GrantKind, GuardedAction
from amoeba.operations.stand_in import Judgement, StandingAnswer, Verdict
from amoeba.operations.stand_in_quotes import (
    CONDITIONS,
    OWN_JUDGMENT_QUOTE,
    Shown,
    decision_quotes,
    look_up_quote,
    rule_quote,
    standing_quote,
)
from amoeba.operations.stand_in_said import said_quote
from amoeba.store.mandate_values import StepPhase
from operations.check_support import COMMIT, on_step, record

ANSWER = StandingAnswer(7, "all", "2026-12-01", "Push after a reviewed merge.")
OTHER = StandingAnswer(8, "all", "2026-12-02", "Merge what a review passed.")
SAID = record(1, "Then push it.")
MANDATE = on_step(101, StepPhase.BUILD)
SHOWN = Shown({7: ANSWER, 8: OTHER}, {1: SAID}, {1: look_up(1)}, "main", MANDATE)
NO_ORDERS: tuple[Order, ...] = ()


def _judged(**cited: Any) -> Judgement:
    return Judgement(Verdict.SETTLED, "Push it.", **cited)


def _by(kind: GrantKind, number: int | None = None, words: str = "push") -> Order:
    is_rule = kind is GrantKind.RULE
    source = Source(
        kind=kind,
        number=number,
        path="CLAUDE.md" if is_rule else None,
        commit=COMMIT if is_rule else None,
        words=words,
    )
    return Order(action=GuardedAction.PUSH, on="main", source=source)


def test_a_rule_that_allows_an_order_is_quoted_with_its_words() -> None:
    order = _by(GrantKind.RULE, words="Push the main branch.")

    assert decision_quotes(_judged(), [order], SHOWN) == (
        " This rests on the rule in `CLAUDE.md`, as committed on `main`: "
        f'"Push the main branch."{CONDITIONS}'
    )


def test_a_mandate_is_quoted_with_the_step_it_allows() -> None:
    order = _by(GrantKind.MANDATE, 3)

    assert decision_quotes(_judged(), [order, order], SHOWN) == (
        " This rests on mandate 3, the user's own instruction to carry on with "
        "initiative 100, now on the build of 101: "
        '"Carry on with 100, each slice end to end.". It allows that step and nothing '
        f"after it; check it with `amoeba list mandates`.{CONDITIONS}"
    )


def test_a_rules_file_only_the_judge_named_is_given_by_its_path() -> None:
    quotes = decision_quotes(_judged(rule="docs/CLAUDE.md"), NO_ORDERS, SHOWN)

    assert quotes == " This rests on the rules file `docs/CLAUDE.md`."


def test_a_decision_with_no_source_says_whose_judgment_it_is() -> None:
    assert decision_quotes(_judged(), NO_ORDERS, SHOWN) == OWN_JUDGMENT_QUOTE


@pytest.mark.parametrize(
    ("cited", "order", "expected"),
    [
        pytest.param(
            {"standing": 7},
            _by(GrantKind.STANDING, 7),
            standing_quote(ANSWER),
            id="standing",
        ),
        pytest.param({"said": 1}, _by(GrantKind.SAID, 1), said_quote(SAID), id="said"),
        pytest.param(
            {"rule": "CLAUDE.md"},
            _by(GrantKind.RULE),
            rule_quote("CLAUDE.md", "main", ("push",)),
            id="rule",
        ),
    ],
)
def test_a_source_that_the_judge_and_an_order_name_is_there_once(
    cited: dict[str, Any], order: Order, expected: str
) -> None:
    quotes = decision_quotes(_judged(**cited), [order, order], SHOWN)

    assert quotes == expected + CONDITIONS


def test_the_judges_sources_come_before_those_of_the_orders() -> None:
    orders = [_by(GrantKind.STANDING, 8), _by(GrantKind.SAID, 1)]

    quotes = decision_quotes(_judged(standing=7, look_ups=(1,)), orders, SHOWN)

    assert quotes == "".join(
        [
            standing_quote(ANSWER),
            look_up_quote(look_up(1)),
            standing_quote(OTHER),
            said_quote(SAID),
            CONDITIONS,
        ]
    )


def test_two_passages_of_one_rules_file_are_one_source() -> None:
    orders = [_by(GrantKind.RULE, words=words) for words in ("push", "merge")]

    quotes = decision_quotes(_judged(), orders, SHOWN)

    assert quotes.count("This rests on") == 1
    assert '`main`: "push" and "merge"' in quotes
