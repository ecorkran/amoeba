"""When a grant for a guarded action holds (slice 323, D4)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import pytest
from pydantic import ValidationError

from amoeba.operations.grants import (
    MISSING_TEXTS,
    Confirmed,
    Facts,
    Missing,
    Order,
    Source,
    amount_in,
    confirm,
    holds_words,
)
from amoeba.operations.guarded_actions import (
    BY_REPLY,
    GrantKind,
    GuardedAction,
    can_grant,
)
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.store.mandate_values import StepPhase
from operations.check_support import on_step

WORDS = "Then go ahead with it, up to $5."
MANDATE = on_step(101, StepPhase.BUILD, words=WORDS)
FACTS = Facts(
    decision="It costs $4.", standing={7: WORDS}, said={3: WORDS}, mandate=MANDATE
)
SOURCES = {
    GrantKind.STANDING: Source(kind=GrantKind.STANDING, number=7, words=WORDS),
    GrantKind.SAID: Source(kind=GrantKind.SAID, number=3, words=WORDS),
    GrantKind.RULE: Source(
        kind=GrantKind.RULE, path="CLAUDE.md", commit="a" * 40, words=WORDS
    ),
    GrantKind.MANDATE: Source(kind=GrantKind.MANDATE, number=3, words=WORDS),
}


def order(
    action: GuardedAction = GuardedAction.PUSH,
    source: Source | None = SOURCES[GrantKind.SAID],
    *,
    amount: float | None = 4.0,
    limit: float | None = 5.0,
) -> Order:
    spends = action is GuardedAction.SPEND
    return Order(
        action=action,
        on="main",
        amount_usd=amount if spends else None,
        limit_usd=limit if spends else None,
        source=source,
    )


def only(found: tuple[Confirmed, ...]) -> Missing | None:
    (one,) = found
    assert (one.missing is None) == (one.why is None)
    return one.missing


@pytest.mark.parametrize("kind", GrantKind)
@pytest.mark.parametrize("action", GuardedAction)
def test_a_grant_holds_as_its_kind_allows(
    kind: GrantKind, action: GuardedAction
) -> None:
    missing = only(confirm([order(action, SOURCES[kind])], FACTS))

    assert missing is (None if can_grant(kind, action) else Missing.NOT_ENOUGH)


@pytest.mark.parametrize("action", ["destroy", "his_alone"])
def test_nothing_named_or_not_allows_what_only_an_answer_does(action: str) -> None:
    found = confirm([order(GuardedAction(action), None)], FACTS)

    assert only(found) is Missing.NOT_ENOUGH


@pytest.mark.parametrize("action", sorted(BY_REPLY))
def test_the_answer_to_the_case_before_allows_it_and_no_other_source_does(
    action: GuardedAction,
) -> None:
    facts = replace(FACTS, said={3: WORDS, 4: WORDS}, reply=3)
    sources = [
        *SOURCES.values(),
        SOURCES[GrantKind.SAID].model_copy(update={"number": 4}),
    ]

    missing = [only(confirm([order(action, source)], facts)) for source in sources]

    assert missing[1] is None
    assert {*missing[:1], *missing[2:]} == {Missing.NOT_ENOUGH}


@pytest.mark.parametrize("action", sorted(BY_REPLY))
@pytest.mark.parametrize(
    ("changed", "missing"),
    [
        ({"stopped": True}, Missing.STOPPED),
        ({"wrote_since": True}, Missing.WROTE_SINCE),
        ({"words_left_out": True}, Missing.WORDS_LEFT_OUT),
        ({"said": {}}, Missing.NO_RECORD),
        ({"said": {3: "No."}}, Missing.NO_SOURCE),
    ],
)
def test_that_answer_is_held_to_what_any_other_words_are(
    action: GuardedAction, changed: dict[str, Any], missing: Missing
) -> None:
    facts = replace(FACTS, reply=3, **changed)

    assert only(confirm([order(action)], facts)) is missing


@pytest.mark.parametrize("action", sorted(BY_REPLY))
def test_that_answer_carries_it_once(action: GuardedAction) -> None:
    facts = replace(FACTS, reply=3)

    first, second = confirm([order(action), order(action)], facts)
    (used,) = confirm([order(action)], replace(facts, uses={(3, action): 12}))

    assert (first.missing, second.missing) == (None, Missing.USED)
    assert used.why is not None and used.why.endswith("in case 12")


def test_that_answer_changes_nothing_for_the_other_actions() -> None:
    others = [action for action in GuardedAction if action not in BY_REPLY]
    for action in others:
        for source in SOURCES.values():
            asked = [order(action, source)]
            assert confirm(asked, replace(FACTS, reply=3)) == confirm(asked, FACTS)


@pytest.mark.parametrize(
    ("source", "missing"),
    [
        (None, Missing.NO_SOURCE),
        (Source(kind=GrantKind.STANDING, number=8, words=WORDS), Missing.WITHDRAWN),
        (Source(kind=GrantKind.SAID, number=8, words=WORDS), Missing.NO_RECORD),
        (Source(kind=GrantKind.SAID, number=3, words="Ship it"), Missing.NO_SOURCE),
        (Source(kind=GrantKind.STANDING, number=7, words="Ship"), Missing.NO_SOURCE),
    ],
)
def test_a_source_that_is_not_there_grants_nothing(
    source: Source | None, missing: Missing
) -> None:
    assert only(confirm([order(source=source)], FACTS)) is missing


_BUILD = on_step(101, StepPhase.BUILD, words=WORDS)


@pytest.mark.parametrize(
    ("mandate", "missing"),
    [
        (None, Missing.MANDATE_OVER),
        (_BUILD.model_copy(update={"number": 4}), Missing.MANDATE_OVER),
        (_BUILD.model_copy(update={"words": "Carry on."}), Missing.NO_SOURCE),
        (_BUILD.model_copy(update={"step": None}), Missing.NOT_ITS_STEP),
    ],
)
@pytest.mark.parametrize("action", ["start_work", "merge"])
def test_a_mandate_that_is_over_or_on_no_step_allows_nothing(
    action: str, mandate: ShownMandate | None, missing: Missing
) -> None:
    asked = [order(GuardedAction(action), SOURCES[GrantKind.MANDATE])]

    assert only(confirm(asked, replace(FACTS, mandate=mandate))) is missing


def test_a_mandate_allows_its_step_more_than_once() -> None:
    merge = order(GuardedAction.MERGE, SOURCES[GrantKind.MANDATE])

    assert [each.missing for each in confirm([merge, merge], FACTS)] == [None, None]


def test_words_past_the_end_of_a_record_say_that_they_are() -> None:
    late = replace(FACTS, said={3: "a long log"}, said_cut=frozenset({3}))

    assert only(confirm((order(),), late)) is Missing.PAST_RECORD
    assert "first 4,000 characters" in MISSING_TEXTS[Missing.PAST_RECORD]


def test_a_record_carries_each_action_once() -> None:
    facts = replace(FACTS, uses={(3, GuardedAction.RELEASE): 12})

    release, push = confirm([order(GuardedAction.RELEASE), order()], facts)

    assert release.missing is Missing.USED
    assert release.why == "said 3 already carried a release, in case 12"
    assert push.missing is None


def test_a_record_carries_an_action_once_within_one_decision() -> None:
    first, second, push = confirm(
        [order(GuardedAction.RELEASE), order(GuardedAction.RELEASE), order()], FACTS
    )

    assert (first.missing, push.missing) == (None, None)
    assert second.missing is Missing.USED
    assert second.why == "said 3 carries a release once, and this decision has two"


def test_a_standing_answer_allows_an_action_twice_in_one_decision() -> None:
    orders = [order(source=SOURCES[GrantKind.STANDING])] * 2

    assert [found.missing for found in confirm(orders, FACTS)] == [None, None]


@pytest.mark.parametrize("action", GuardedAction)
def test_each_use_is_told_in_words(action: GuardedAction) -> None:
    if not can_grant(GrantKind.SAID, action):
        return
    (found,) = confirm([order(action)], replace(FACTS, uses={(3, action): 1}))

    assert found.missing is Missing.USED
    assert found.why is not None and "{" not in found.why


def test_a_standing_answer_has_no_such_limit() -> None:
    facts = replace(FACTS, uses={(7, GuardedAction.PUSH): 1})

    assert only(confirm([order(source=SOURCES[GrantKind.STANDING])], facts)) is None


@pytest.mark.parametrize(
    ("decision", "amount", "limit", "granted"),
    [
        ("It costs $4.", 4.0, 5.0, True),
        ("It costs $5.00.", 5.0, 5.0, True),
        ("It costs $500.", 500.0, 5.0, False),
        ("It costs $500.", 4.0, 5.0, False),
        ("Buy it.", None, 5.0, False),
        ("It costs $4.", 4.0, None, False),
        ("It costs $4.", 4.0, 50.0, False),
    ],
)
def test_a_spend_stays_within_the_stated_limit(
    decision: str, amount: float | None, limit: float | None, granted: bool
) -> None:
    spend = order(GuardedAction.SPEND, amount=amount, limit=limit)

    missing = only(confirm([spend], replace(FACTS, decision=decision)))

    assert missing is (None if granted else Missing.OVER_AMOUNT)


@pytest.mark.parametrize(
    ("facts", "missing"),
    [
        (replace(FACTS, stopped=True), Missing.STOPPED),
        (replace(FACTS, wrote_since=True), Missing.WROTE_SINCE),
        (replace(FACTS, words_left_out=True), Missing.WORDS_LEFT_OUT),
    ],
)
def test_what_withholds_every_order(facts: Facts, missing: Missing) -> None:
    orders = [order(source=source) for source in SOURCES.values()]

    assert {found.missing for found in confirm(orders, facts)} == {missing}
    assert confirm([], facts) == ()


def test_a_granted_order_stands_beside_one_that_is_not() -> None:
    release = order(GuardedAction.RELEASE, SOURCES[GrantKind.RULE])

    push, held = confirm([order(), release], FACTS)

    assert push == Confirmed(order())
    assert held.order == release
    assert held.missing is Missing.NOT_ENOUGH


def test_every_reason_has_a_text() -> None:
    assert set(MISSING_TEXTS) == set(Missing)
    assert all(MISSING_TEXTS.values())


@pytest.mark.parametrize(
    "words",
    [
        "“Then release it”",
        "THEN   release\nit",
        "**then** `release` it!",
        "then release it",
    ],
)
def test_words_count_by_their_letters_and_digits(words: str) -> None:
    assert holds_words("Finish it, then *release* it.", words)


@pytest.mark.parametrize("words", ["", " ", "…", "?!", "release 0.9"])
def test_words_that_are_not_there_are_not_held(words: str) -> None:
    assert not holds_words("Finish it… then release it?!", words)


@pytest.mark.parametrize(
    ("text", "amount", "there"),
    [
        ("up to $5", 5.0, True),
        ("up to $5.", 5.0, True),
        ("5.00 dollars", 5.0, True),
        ("$1,200 at most", 1200.0, True),
        ("$1200.50", 1200.5, True),
        ("$.50", 0.5, True),
        ("$50", 5.0, False),
        ("$0.5", 5.0, False),
        ("$5k", 5.0, False),
        ("release 5.1.2", 5.1, False),
        ("release 1.5.2", 5.0, False),
        ("$1,200", 200.0, False),
        ("five dollars", 5.0, False),
    ],
)
def test_an_amount_is_looked_for_in_figures(
    text: str, amount: float, there: bool
) -> None:
    assert amount_in(text, amount) is there


@pytest.mark.parametrize(
    "fields",
    [
        {"kind": "said", "words": "yes"},
        {"kind": "rule", "words": "yes", "path": "CLAUDE.md"},
        {"kind": "rule", "words": "yes", "path": "A", "commit": "b", "number": 1},
        {"kind": "said", "words": "yes", "number": 1, "path": "CLAUDE.md"},
        {"kind": "said", "words": "", "number": 1},
        {"kind": "said", "words": "marked" * 200, "number": 1},
    ],
)
def test_a_source_names_a_record_or_a_file(fields: dict[str, object]) -> None:
    with pytest.raises(ValidationError) as error:
        Source.model_validate(fields)

    assert "marked" not in str(error.value)


def test_only_a_spend_has_amounts() -> None:
    with pytest.raises(ValidationError):
        Order(action=GuardedAction.PUSH, on="main", amount_usd=1.0)
