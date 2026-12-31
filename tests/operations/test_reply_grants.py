"""What an answer on Amoeba's page allows, and a message there never (slice 324, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from amoeba.operations.case_recommendation import TAKEN_OPENING
from amoeba.operations.grants import MISSING_TEXTS, Missing
from amoeba.operations.guarded_actions import BY_REPLY
from amoeba.store.case_values import CaseReason, CaseState
from amoeba.store.vocabulary import Door
from operations.case_steps_support import (
    check_document,
    order_document,
    rule_source,
    said_source,
    standing_source,
)
from operations.page_words_rig import RECOMMENDED, TWO, PageRig, open_page_rig

YES = "Yes, do it."
OTHER = "conversation-2"
EACH_BY_REPLY = pytest.mark.parametrize("action", sorted(BY_REPLY))


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[PageRig]:
    yield from open_page_rig(tmp_path)


def _settled(rig: PageRig, number: int) -> bool:
    return rig.case(number).status.state is CaseState.SETTLED


def _why(rig: PageRig, number: int) -> str:
    case = rig.case(number)
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.NO_GRANT,
    )
    assert case.detail is not None
    return case.detail


# --- a release -----------------------------------------------------------------


def test_an_answer_allows_one_release_and_not_a_second(rig: PageRig) -> None:
    said = rig.answers_on_page(rig.asks(), YES)
    order = order_document("release", said_source(said, YES))

    first, second = rig.decides(order), rig.decides(order)

    assert _settled(rig, first)
    (basis,) = rig.case(first).based_on
    assert (basis.number, basis.text, basis.question) == (
        said,
        YES,
        "Release 0.9.0 now?",
    )
    assert f"said {said} already carried a release, in case {first}" in _why(
        rig, second
    )


def test_an_answer_to_an_earlier_case_still_allows_a_release(rig: PageRig) -> None:
    said = rig.answers_on_page(rig.asks(), YES)
    rig.decides()

    assert _settled(rig, rig.decides(order_document("release", said_source(said, YES))))


def test_do_this_allows_what_was_recommended(rig: PageRig) -> None:
    said = rig.answers_on_page(rig.asks())
    words = f"{TAKEN_OPENING}{RECOMMENDED}"

    assert _settled(
        rig, rig.decides(order_document("release", said_source(said, words)))
    )


@pytest.mark.parametrize("door", [Door.CLI, Door.MCP])
def test_the_same_words_from_another_door_have_no_number_and_allow_nothing(
    rig: PageRig, door: Door
) -> None:
    case = rig.asks()
    typed = rig.say("entry-other", YES, conversation=OTHER)

    assert rig.answers(case, YES, door) is None

    # Whatever number the check gives for them, it is none of this conversation's.
    for number in (typed, typed + 1):
        withheld = rig.decides(order_document("release", said_source(number, YES)))
        assert MISSING_TEXTS[Missing.NO_RECORD] in _why(rig, withheld)


def test_an_answer_to_a_case_of_another_session_allows_nothing_here(
    rig: PageRig,
) -> None:
    rig.is_in(TWO, OTHER)
    said = rig.answers_on_page(rig.asks(OTHER), YES)

    withheld = rig.decides(order_document("release", said_source(said, YES)))

    assert MISSING_TEXTS[Missing.NO_RECORD] in _why(rig, withheld)


def test_a_message_from_the_page_allows_nothing(rig: PageRig) -> None:
    said = rig.writes(YES)

    withheld = rig.decides(order_document("release", said_source(said, YES)))

    assert MISSING_TEXTS[Missing.NO_RECORD] in _why(rig, withheld)


# --- what is always the user's --------------------------------------------------


@EACH_BY_REPLY
def test_the_answer_to_the_case_before_allows_it_once(
    rig: PageRig, action: str
) -> None:
    said = rig.answers_on_page(rig.asks(), YES)
    order = order_document(action, said_source(said, YES))

    first, second = rig.decides(order), rig.decides(order)

    assert _settled(rig, first)
    assert MISSING_TEXTS[Missing.NOT_ENOUGH] in _why(rig, second)


@EACH_BY_REPLY
def test_one_answer_allows_it_once_in_one_decision(rig: PageRig, action: str) -> None:
    said = rig.answers_on_page(rig.asks(), YES)
    order = order_document(action, said_source(said, YES))

    why = _why(rig, rig.decides(order, order))

    assert f"said {said} carries" in why


@EACH_BY_REPLY
def test_a_case_opened_in_between_ends_it(rig: PageRig, action: str) -> None:
    said = rig.answers_on_page(rig.asks(), YES)
    rig.decides()

    withheld = rig.decides(order_document(action, said_source(said, YES)))

    assert MISSING_TEXTS[Missing.NOT_ENOUGH] in _why(rig, withheld)


@EACH_BY_REPLY
def test_no_other_source_allows_it_beside_the_answer(rig: PageRig, action: str) -> None:
    words = "You may do it."
    typed, standing = rig.say("entry-1", words), rig.stand(words)
    earlier = rig.answers_on_page(rig.asks(), words)
    message = rig.writes(words)
    rig.answers(rig.asks(), YES)

    withheld = rig.decides(
        order_document(action, said_source(typed, words)),
        order_document(action, standing_source(standing, words)),
        order_document(action, rule_source(words)),
        order_document(action, said_source(earlier, words)),
        order_document(action, said_source(message, words)),
        order_document(action),
    )

    orders = rig.orders(withheld)
    assert [order.missing for order in orders] == [
        *[MISSING_TEXTS[Missing.NOT_ENOUGH]] * 5,
        MISSING_TEXTS[Missing.NO_SOURCE],
    ]


@EACH_BY_REPLY
@pytest.mark.parametrize("door", [Door.CLI, Door.MCP])
def test_an_answer_from_another_door_allows_it_never(
    rig: PageRig, action: str, door: Door
) -> None:
    earlier = rig.answers_on_page(rig.asks(), YES)
    rig.answers(rig.asks(), YES, door)

    withheld = rig.decides(order_document(action, said_source(earlier, YES)))

    assert MISSING_TEXTS[Missing.NOT_ENOUGH] in _why(rig, withheld)


@EACH_BY_REPLY
@pytest.mark.parametrize(
    ("changed", "missing"),
    [
        ({"stopped": True}, Missing.STOPPED),
        ({"words_left_out": True}, Missing.WORDS_LEFT_OUT),
    ],
)
def test_a_stop_after_the_answer_withholds_it(
    rig: PageRig, action: str, changed: dict[str, bool], missing: Missing
) -> None:
    said = rig.answers_on_page(rig.asks(), YES)
    number = rig.opens()
    order = order_document(action, said_source(said, YES))

    rig.settle(number, check=check_document(order, **changed))

    assert MISSING_TEXTS[missing] in _why(rig, number)


@EACH_BY_REPLY
def test_words_that_are_not_in_the_answer_allow_nothing(
    rig: PageRig, action: str
) -> None:
    said = rig.answers_on_page(rig.asks(), YES)

    withheld = rig.decides(order_document(action, said_source(said, "delete it all")))

    assert MISSING_TEXTS[Missing.NO_SOURCE] in _why(rig, withheld)
