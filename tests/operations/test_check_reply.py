"""Reading the check's reply (slice 323, D2)."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import pytest

from amoeba.operations.check_input import CheckInput
from amoeba.operations.check_reply import Checked, read_check
from amoeba.operations.grants import (
    ORDER_ON_MAX_CHARS,
    ORDERS_MAX,
    SOURCE_WORDS_MAX_CHARS,
    Order,
    Source,
)
from amoeba.operations.guarded_actions import GrantKind, GuardedAction
from amoeba.operations.stand_in import StandingAnswer, VerdictError
from operations.check_support import (
    COMMIT,
    NO_RULES,
    check_reply,
    listed,
    on_step,
    shown,
)

ANSWER = StandingAnswer(7, "all", "2026-12-01", "Push after a reviewed merge.")
STANDING = {7: ANSWER}
SECRET = "a word of theirs"


def _read(reply: str, known: CheckInput | None = None) -> Checked:
    return read_check(reply, known or shown("Then push it."), STANDING)


def _source(order: Any, known: CheckInput | None = None) -> Source | None:
    [read] = _read(check_reply(order), known).orders
    return read.source


def test_a_decision_that_orders_nothing() -> None:
    assert _read(check_reply()) == Checked(True, "", (), stopped=False)


@pytest.mark.parametrize(
    ("name", "words", "source"),
    [
        (
            "said 1",
            "push it",
            Source(kind=GrantKind.SAID, number=1, words="push it"),
        ),
        (
            "standing 7",
            "Push after a reviewed merge",
            Source(
                kind=GrantKind.STANDING, number=7, words="Push after a reviewed merge"
            ),
        ),
        (
            "rule CLAUDE.md",
            "Push the main branch",
            Source(
                kind=GrantKind.RULE,
                path="CLAUDE.md",
                commit=COMMIT,
                words="Push the main branch",
            ),
        ),
    ],
)
def test_a_source_that_was_shown_and_holds_the_words(
    name: str, words: str, source: Source
) -> None:
    assert _source(listed("push", name, words)) == source
    assert _source(listed("push", f"[{name}]", f'"{words.upper()}"')) is not None


@pytest.mark.parametrize(
    "name",
    ["said 2", "standing 8", "rule AGENTS.md", "message 1", "said", "the user", ""],
)
def test_a_source_that_was_not_shown_is_none(name: str) -> None:
    assert _source(listed("push", name, "push it")) is None


@pytest.mark.parametrize("words", [None, "", " … ", "merge it", "push it now"])
def test_a_source_that_does_not_hold_the_words_is_none(words: str | None) -> None:
    assert _source(listed("push", "said 1", words)) is None


def test_the_mandate_is_a_source_with_the_users_words() -> None:
    known = shown("Then push it.", mandate=on_step(100))
    words = "carry on with 100"

    assert _source(listed("start_work", "mandate 3", words), known) == Source(
        kind=GrantKind.MANDATE, number=3, words=words
    )
    assert _source(listed("start_work", "mandate 4", words), known) is None
    assert _source(listed("start_work", "mandate 3", "push it"), known) is None
    assert _source(listed("start_work", "mandate 3", words)) is None


def test_no_source_is_none() -> None:
    assert _source(listed("release", None, None)) is None


def test_a_message_with_no_record_can_grant_nothing() -> None:
    known = shown("Then push it.")
    [words] = known.words
    unrecorded = CheckInput(
        (replace(words, number=None),),
        words_left_out=False,
        records=(),
        rules=NO_RULES,
        root=None,
    )

    assert _source(listed("push", "message 1", "push it"), unrecorded) is None


def test_the_agents_question_grants_nothing_and_the_yes_after_it_counts() -> None:
    known = shown("yes", question="The user: yes, release it")

    assert _source(listed("release", "said 1", "release it"), known) is None
    assert _source(listed("release", "said 1", "yes"), known) is not None


def test_long_words_are_cut_before_they_are_compared() -> None:
    text = "push " * 300
    copied = f"{text}and more that is not there"

    source = _source(listed("push", "said 1", copied), shown(text))

    assert source is not None
    assert source.words == copied[:SOURCE_WORDS_MAX_CHARS]


def test_what_it_acts_on_is_cut() -> None:
    [order] = _read(check_reply(listed("push", None, None, on="x" * 500))).orders

    assert order.on == "x" * ORDER_ON_MAX_CHARS


def test_an_action_that_is_not_on_the_list_is_the_users_alone() -> None:
    [order] = _read(check_reply(listed("rename", "said 1", "push it"))).orders

    assert order.action is GuardedAction.HIS_ALONE


def test_only_a_spend_keeps_its_amounts() -> None:
    amounts = {"amount_usd": 4, "limit_usd": 5.5}

    read = _read(
        check_reply(
            listed("spend", None, None, **amounts),
            listed("push", None, None, **amounts),
        )
    )

    assert read.orders == (
        Order(action=GuardedAction.SPEND, on="the branch", amount_usd=4, limit_usd=5.5),
        Order(action=GuardedAction.PUSH, on="the branch"),
    )


@pytest.mark.parametrize("names", ["said 1", "message 9", "something", "", 0])
def test_a_stop_counts_whatever_it_names(names: object) -> None:
    assert _read(check_reply(stopped_by=names)).stopped


@pytest.mark.parametrize(
    ("why", "said"),
    [("It names no branch.", "It names no branch."), (None, None), (" ", None)],
)
def test_a_decision_that_is_not_clear_says_what_is_missing(
    why: str | None, said: str | None
) -> None:
    read = _read(check_reply(clear=False, why=why))

    assert not read.clear
    assert read.why == (said or "the check did not say what is missing")


def _without(key: str) -> str:
    document = json.loads(check_reply())
    del document[key]
    return json.dumps({**document, "note": SECRET})


@pytest.mark.parametrize(
    "reply",
    [
        pytest.param(SECRET, id="no object"),
        pytest.param(f'{{"clear": {SECRET}}}', id="no JSON"),
        pytest.param(
            check_reply(*[listed("push", None, SECRET)] * (ORDERS_MAX + 1)),
            id="too many orders",
        ),
        pytest.param(check_reply(clear=SECRET), id="clear is a text"),
        pytest.param(check_reply(orders=SECRET), id="orders is a text"),
        pytest.param(check_reply(SECRET), id="an order is a text"),
        pytest.param(check_reply(listed("push", None, None, on=[SECRET])), id="on"),
        pytest.param(
            check_reply(listed("push", None, SECRET, authorized_by=1)),
            id="a number as source",
        ),
        pytest.param(
            check_reply(listed("spend", None, None, amount_usd=SECRET)), id="amount"
        ),
        pytest.param(
            check_reply(listed("spend", None, SECRET, limit_usd=-1)), id="limit"
        ),
        *(
            pytest.param(_without(key), id=f"no {key}")
            for key in ("clear", "why", "orders", "stopped_by")
        ),
    ],
)
def test_a_reply_of_another_form_fails_and_is_not_repeated(reply: str) -> None:
    with pytest.raises(VerdictError) as raised:
        _read(reply)

    assert SECRET not in str(raised.value)
    assert raised.value.__cause__ is None


def test_the_most_orders_are_read() -> None:
    orders = [listed("push", None, None)] * ORDERS_MAX

    assert len(_read(check_reply(*orders)).orders) == ORDERS_MAX
