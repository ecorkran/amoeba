"""The two readings of what the user says about carrying on (slice 325, D2 and D8). The
model is a stub; ``tests/live`` asks a real one."""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from claude_stub import Rule, install_claude, printed

from amoeba.operations.check_input import TypedWords
from amoeba.operations.mandate_orders import OrderRead, StopRead
from amoeba.operations.mandate_outcomes import Reading, WordsSay
from amoeba.operations.mandate_parts import MandateParts, StopPart
from amoeba.operations.mandate_words import (
    GIVE_FILE_NAME,
    GIVE_OPENING,
    READ_FILE_NAME,
    READ_OPENING,
    WordsLimits,
    order_in,
    order_prompt,
    read_order,
    read_since,
    since_in,
    since_prompt,
)
from amoeba.operations.stand_in import CostLimitReached, StandInError, VerdictError
from amoeba.operations.stand_in_check import CHECK_OPENING
from amoeba.operations.stand_in_rewrite import REWRITE_OPENING
from amoeba.store.mandate_values import StepPhase, WorkOrder

ORDERED = (
    'Carry on with 100, each slice "end to end", as far as the tasks of 104. Stop '
    "before 102, and not if a design gets over 600 lines."
)
LIMITS = WordsLimits(model="opus", seconds=30, max_cost_usd=0.5)
PARTS = MandateParts(
    initiative=100,
    order=WorkOrder.SLICES,
    stops=(StopPart(slice=102),),
    conditions=("not if a design gets over 600 lines",),
)


def _typed(
    text: str = ORDERED,
    *,
    number: int | None = 12,
    question: str | None = None,
    cut: bool = False,
) -> TypedWords:
    at = datetime(2026, 12, 31, 9, 30, tzinfo=UTC)
    return TypedWords(number, at, text, question, cut)


def _reply(**changed: object) -> str:
    whole: dict[str, Any] = {
        "orders_it": True,
        "order": {"is": "slices", "words": "each slice end to end"},
        "extent": {
            "through": "tasks",
            "first_slice": None,
            "last_slice": 104,
            "words": "as far as the tasks of 104",
        },
        "stops": [
            {"words": "Stop before 102", "slice": 102, "phase": None},
            {
                "words": "not if a design gets over 600 lines",
                "slice": None,
                "phase": None,
            },
        ],
    }
    return json.dumps({**whole, **changed})


# --- What they ordered ---------------------------------------------------------------


def test_an_order_is_read_whole() -> None:
    """In quotes or not: the words are held by their letters."""
    assert order_in(f"```json\n{_reply()}\n```", [_typed()]) == OrderRead(
        orders_it=True,
        order=WorkOrder.SLICES,
        order_words="each slice end to end",
        through=StepPhase.TASKS,
        last_slice=104,
        extent_words="as far as the tasks of 104",
        stops=(
            StopRead("Stop before 102", 102),
            StopRead("not if a design gets over 600 lines"),
        ),
    )


def test_an_order_with_no_end_goes_to_the_last_merge() -> None:
    read = order_in(_reply(order=None, extent=None, stops=[]), [_typed()])

    assert read == OrderRead(orders_it=True)
    assert (read.through, read.last_slice) == (StepPhase.BUILD, None)


def test_words_can_be_in_any_of_the_records() -> None:
    first = _typed("Carry on with 100.")
    second = _typed("each slice end to end", number=14)

    read = order_in(_reply(extent=None, stops=[]), [first, second])

    assert read.order_words == "each slice end to end"


INVENTED = "stop before 103"


@pytest.mark.parametrize(
    "changed",
    [
        {"stops": [{"words": INVENTED, "slice": 103, "phase": None}]},
        {"order": {"is": "slices", "words": INVENTED}},
        {
            "extent": {
                "through": None,
                "first_slice": None,
                "last_slice": 103,
                "words": INVENTED,
            }
        },
        {"stops": [{"words": "", "slice": 102, "phase": None}]},
    ],
)
def test_words_that_they_did_not_write_make_it_fail(changed: dict[str, object]) -> None:
    """Also when the agent wrote them in the text before."""
    typed = _typed(question="Shall I stop before 103?")

    with pytest.raises(VerdictError, match="did not write") as raised:
        order_in(_reply(**changed), [typed])

    assert INVENTED not in str(raised.value)


BAD_FORMS: list[tuple[str, str]] = [
    ("I cannot tell.", "no JSON object"),
    ("{orders_it: yes}", "not JSON"),
    (_reply(orders_it="true"), "orders_it"),
    (_reply(orders_it=None), "orders_it"),
    (_reply(order="slices"), "order"),
    (_reply(order={"is": "backwards", "words": "end to end"}), r"order\.is"),
    (_reply(stops=None), "stops"),
    (
        _reply(stops=[{"words": "before 102", "slice": "102", "phase": None}]),
        r"stops\.0\.slice",
    ),
    (
        _reply(stops=[{"words": "before 102", "slice": 102, "phase": "review"}]),
        r"stops\.0\.phase",
    ),
    ("{}", "orders_it"),
]


@pytest.mark.parametrize(("reply", "why"), BAD_FORMS)
def test_a_reply_of_another_form_fails(reply: str, why: str) -> None:
    with pytest.raises(VerdictError, match=why) as raised:
        order_in(reply, [_typed()])

    assert "end to end" not in str(raised.value)


def test_a_part_of_a_message_is_not_enough() -> None:
    """The stop may be in the rest."""
    with pytest.raises(VerdictError, match="only a part"):
        order_in(_reply(), [_typed(cut=True)])


def test_the_first_prompt_shows_their_words_apart_from_the_agents() -> None:
    first = _typed(question="I would do\nall designs first.")
    prompt = order_prompt(100, "Notes", [first, _typed("And 105.", number=14)])

    assert prompt.startswith(GIVE_OPENING)
    material = prompt[prompt.index("=== The initiative ===") :]
    assert material == (
        "=== The initiative ===\n100: Notes\n\n"
        "=== The user's words, oldest first ===\n"
        "[said 12] 2026-12-31 09:30 UTC\n"
        "The agent's text just before:\n| I would do\n| all designs first.\n"
        f"The user:\n{ORDERED}\n\n"
        "[said 14] 2026-12-31 09:30 UTC\nThe user:\nAnd 105.\n"
    )


# --- What they wrote since -----------------------------------------------------------


def _since(says: object, words: object = None) -> str:
    return json.dumps({"says": says, "words": words})


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        (_since("go_on", "go on"), Reading(says=WordsSay.GO_ON, words="go on")),
        (_since("hold", "wait"), Reading(says=WordsSay.HOLD, words="wait")),
        (_since("neither"), Reading(says=WordsSay.NEITHER)),
        (_since("neither", "thanks"), Reading(says=WordsSay.NEITHER)),
    ],
)
def test_what_they_wrote_is_one_of_three(reply: str, expected: Reading) -> None:
    typed = [_typed("Thanks. Please go on."), _typed("No, wait with 102.")]

    assert since_in(reply, typed) == expected


@pytest.mark.parametrize("says", ["go_on", "hold"])
@pytest.mark.parametrize("words", [None, "", "carry on then"])
def test_words_that_are_not_theirs_hold(says: str, words: str | None) -> None:
    """What is quoted then is the last thing they wrote."""
    typed = [_typed("Thanks."), _typed("Look at 102 too.", question="carry on then?")]

    assert since_in(_since(says, words), typed) == Reading(
        says=WordsSay.HOLD, words="Look at 102 too."
    )


def test_go_on_in_a_message_of_which_a_part_is_known_holds() -> None:
    typed = [_typed("go on", cut=True)]

    assert since_in(_since("go_on", "go on"), typed).says is WordsSay.HOLD
    assert since_in(_since("neither"), typed).says is WordsSay.NEITHER


@pytest.mark.parametrize(
    "reply",
    ["fine", _since("maybe"), _since(None), _since("failed"), _since("hold", 5), "{}"],
)
def test_a_reply_of_another_form_is_no_reading(reply: str) -> None:
    with pytest.raises(VerdictError):
        since_in(reply, [_typed("wait")])


def test_the_second_prompt_shows_the_mandate_and_what_holds_it() -> None:
    held_by = "Stopped before 102, as you asked. Go on with its design?"
    prompt = since_prompt(PARTS, ORDERED, held_by, [_typed("yes", number=None)])

    assert prompt.startswith(READ_OPENING)
    material = prompt[prompt.index("=== The plan of work as recorded ===") :]
    assert material == (
        "=== The plan of work as recorded ===\n"
        "Initiative 100: each slice end to end, to the last merge · stops before 102\n"
        "They also said: not if a design gets over 600 lines\n\n"
        "=== The user's words that ordered it ===\n"
        f"{ORDERED}\n\n"
        "=== What holds it now ===\n"
        f"{held_by}\n\n"
        "=== What the user has written since, oldest first ===\n"
        "[message 1] 2026-12-31 09:30 UTC\nThe user:\nyes\n"
    )
    standing = since_prompt(PARTS, ORDERED, None, [_typed("yes")])
    assert "=== What holds it now ===\n(nothing: it goes on)\n" in standing


# --- Both calls ----------------------------------------------------------------------


def _order_call(stopped: threading.Event | None = None) -> object:
    return read_order(100, "Notes", [_typed()], LIMITS, stopped=stopped)


def _since_call(stopped: threading.Event | None = None) -> object:
    return read_since(PARTS, ORDERED, None, [_typed("wait")], LIMITS, stopped=stopped)


CALLS = [
    pytest.param(_order_call, GIVE_OPENING, _reply(), id="the order"),
    pytest.param(_since_call, READ_OPENING, _since("hold", "wait"), id="since"),
]


@pytest.mark.parametrize(("call", "opening", "reply"), CALLS)
def test_a_reading_is_one_call_with_no_tools_and_its_own_limits(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    call: Callable[..., object],
    opening: str,
    reply: str,
) -> None:
    stub = install_claude(tmp_path, monkeypatch, Rule(printed(result=reply)))

    assert isinstance(call(threading.Event()), OrderRead | Reading)

    [made] = stub.calls
    assert made.prompt.startswith(opening)
    assert (made.option("--model"), made.option("--tools")) == ("opus", "")
    assert made.option("--max-budget-usd") == "0.5"
    assert made.sources is None


@pytest.mark.parametrize(("call", "opening", "reply"), CALLS)
def test_a_reading_that_cannot_be_used_failed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    call: Callable[..., object],
    opening: str,
    reply: str,
) -> None:
    cost = printed(result="I cannot tell.", total_cost_usd=0.2)
    install_claude(tmp_path / "words", monkeypatch, Rule(cost))
    with pytest.raises(StandInError, match="no JSON object") as raised:
        call()
    assert raised.value.cost_usd == 0.2

    limit = printed("result", subtype="error_max_budget_usd", is_error=True)
    install_claude(tmp_path / "limit", monkeypatch, Rule(limit, exit_code=1))
    with pytest.raises(CostLimitReached):
        call()

    stopped = threading.Event()
    stopped.set()
    with pytest.raises(StandInError, match="was stopped"):
        call(stopped)


def test_each_file_opens_as_no_other_prompt_does() -> None:
    openings = [GIVE_OPENING, READ_OPENING, CHECK_OPENING, REWRITE_OPENING]
    for one in openings:
        assert not any(other.startswith(one) for other in openings if other != one)
    beside = Path(order_in.__code__.co_filename).parent
    for name, opening in (
        (GIVE_FILE_NAME, GIVE_OPENING),
        (READ_FILE_NAME, READ_OPENING),
    ):
        assert (beside / name).read_text(encoding="utf-8").startswith(opening)


@pytest.mark.parametrize("name", [GIVE_FILE_NAME, READ_FILE_NAME])
def test_no_file_has_an_answer_that_a_model_could_copy(name: str) -> None:
    """No slice by a number, and no reply that is filled in."""
    beside = Path(order_in.__code__.co_filename).parent
    text = (beside / name).read_text(encoding="utf-8")

    assert not [character for character in text if character.isdigit()]
    form = next(line for line in text.splitlines() if line.startswith("{"))
    with pytest.raises(json.JSONDecodeError):
        json.loads(form)
