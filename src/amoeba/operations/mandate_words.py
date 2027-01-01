"""What the user's own words say about carrying on, read by a model (slice 325, D2 and
D8). Client-part code: it runs ``claude``.

One call reads what they ordered, before a mandate is recorded, and one what they wrote
since the last look. Neither is told what the agent made of it. Both go through
``ask_plain``. No error here holds their words.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from amoeba.operations.check_input import TypedWords
from amoeba.operations.grants import holds_words
from amoeba.operations.mandate_orders import OrderRead, StopRead
from amoeba.operations.mandate_outcomes import Reading, WordsSay
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_texts import parts_words
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.operations.stand_in import StandInError, VerdictError, reply_object
from amoeba.operations.stand_in_check import ask_plain, words_text
from amoeba.store.mandate_values import StepPhase, WorkOrder

GIVE_FILE_NAME: Final = "mandate_give.md"
READ_FILE_NAME: Final = "mandate_read.md"
#: How each begins, and no other prompt: a stand-in for the model knows the call by it.
GIVE_OPENING: Final = "You read what a user told an AI coding agent"
READ_OPENING: Final = "You read what a user wrote to an AI coding agent"


@dataclass(frozen=True)
class WordsLimits:
    """The model of one reading, and what it may take."""

    model: str
    seconds: float
    max_cost_usd: float


# --- What they ordered (D2) --------------------------------------------------------


class _Reply(BaseModel):
    """An error of these names a field and what is wrong with it, never its value."""

    model_config = ConfigDict(
        extra="ignore", frozen=True, strict=True, hide_input_in_errors=True
    )


class _OrderPart(_Reply):
    named: Annotated[WorkOrder, Field(alias="is")]
    words: str


class _ExtentPart(_Reply):
    through: StepPhase | None
    first_slice: int | None
    last_slice: int | None
    words: str


class _StopPart(_Reply):
    words: str
    slice: int | None
    phase: StepPhase | None


class _Order(_Reply):
    orders_it: bool
    order: _OrderPart | None
    extent: _ExtentPart | None
    stops: list[_StopPart]


def read_order(  # noqa: PLR0913 - the initiative, the words and the call's bounds
    initiative: int,
    name: str,
    typed: Sequence[TypedWords],
    limits: WordsLimits,
    *,
    stopped: threading.Event | None = None,
) -> OrderRead:
    """What the user's words order about the initiative.

    Raises:
        StandInError: The call failed, or its reply cannot be used. Nothing is known
            then.
    """
    prompt = order_prompt(initiative, name, typed)
    return _asked(prompt, limits, stopped, lambda reply: order_in(reply, typed))


def order_prompt(initiative: int, name: str, typed: Iterable[TypedWords]) -> str:
    return (
        f"{_instructions(GIVE_FILE_NAME)}\n"
        "=== The initiative ===\n"
        f"{initiative}: {name}\n\n"
        "=== The user's words, oldest first ===\n"
        f"{words_text(typed)}\n"
    )


def order_in(reply: str, typed: Sequence[TypedWords]) -> OrderRead:
    """The model's reply about these words, read strictly.

    Raises:
        VerdictError: It has not the form it was asked for, copies what they did not
            write, or was given only a part of a long message, which may hold a stop.
    """
    if any(words.cut for words in typed):
        raise VerdictError("only a part of the user's words is known")
    read = _validated(_Order, reply)
    order, extent = read.order, read.extent
    copied = [
        *([order.words] if order else []),
        *([extent.words] if extent else []),
        *(stop.words for stop in read.stops),
    ]
    if not all(_wrote(typed, words) for words in copied):
        raise VerdictError("the reply copies words that the user did not write")
    return OrderRead(
        orders_it=read.orders_it,
        order=order and order.named,
        order_words=order.words if order else "",
        through=(extent and extent.through) or StepPhase.BUILD,
        first_slice=extent and extent.first_slice,
        last_slice=extent and extent.last_slice,
        extent_words=extent.words if extent else "",
        stops=tuple(StopRead(one.words, one.slice, one.phase) for one in read.stops),
    )


# --- What they wrote since (D8) ----------------------------------------------------


class _Since(_Reply):
    says: Literal[WordsSay.GO_ON, WordsSay.HOLD, WordsSay.NEITHER]
    words: str | None


def read_since(  # noqa: PLR0913 - the mandate, the words and the call's bounds
    parts: MandateParts,
    given_words: str,
    held_by: str | None,
    typed: Sequence[TypedWords],
    limits: WordsLimits,
    *,
    stopped: threading.Event | None = None,
) -> Reading:
    """What the user wrote since the last look says about the mandate. ``held_by`` is
    the question of the hold; null while it stands.

    Raises:
        StandInError: The call failed, or its reply cannot be used. The words count as
            unread then.
    """
    prompt = since_prompt(parts, given_words, held_by, typed)
    return _asked(prompt, limits, stopped, lambda reply: since_in(reply, typed))


def since_prompt(
    parts: MandateParts,
    given_words: str,
    held_by: str | None,
    typed: Iterable[TypedWords],
) -> str:
    conditions = "".join(f"\nThey also said: {one}" for one in parts.conditions)
    return (
        f"{_instructions(READ_FILE_NAME)}\n"
        "=== The plan of work as recorded ===\n"
        f"Initiative {parts.initiative}: {parts_words(parts)}{conditions}\n\n"
        "=== The user's words that ordered it ===\n"
        f"{given_words}\n\n"
        "=== What holds it now ===\n"
        f"{held_by or '(nothing: it goes on)'}\n\n"
        "=== What the user has written since, oldest first ===\n"
        f"{words_text(typed)}\n"
    )


def since_in(reply: str, typed: Sequence[TypedWords]) -> Reading:
    """The model's reply about these words. In doubt it is ``hold``: so it is when the
    words of a ``go_on`` are not theirs, or a part of what they wrote is not known.

    Raises:
        VerdictError: It has not the form it was asked for.
    """
    read = _validated(_Since, reply)
    if read.says is WordsSay.NEITHER:
        return Reading(says=read.says)
    copied = (read.words or "").strip()
    theirs = _wrote(typed, copied)
    goes_on = (
        read.says is WordsSay.GO_ON and theirs and not any(one.cut for one in typed)
    )
    # What the question of the hold quotes is always something they wrote.
    words = copied if theirs else typed[-1].text
    return Reading(
        says=WordsSay.GO_ON if goes_on else WordsSay.HOLD,
        words=words[:SAID_TEXT_MAX_CHARS],
    )


# --- Both --------------------------------------------------------------------------


def _asked[Read](
    prompt: str,
    limits: WordsLimits,
    stopped: threading.Event | None,
    read: Callable[[str], Read],
) -> Read:
    """What ``read`` finds in the reply to ``prompt``.

    Raises:
        StandInError: The call failed, or ``read`` refused its reply.
    """
    result = ask_plain(
        prompt,
        limits.model,
        limits.seconds,
        max_cost_usd=limits.max_cost_usd,
        stopped=stopped,
    )
    try:
        return read(result.text)
    except VerdictError as error:
        raise StandInError(str(error), result.cost_usd) from error


def _instructions(name: str) -> str:
    return Path(__file__).with_name(name).read_text(encoding="utf-8")


def _wrote(typed: Iterable[TypedWords], words: str) -> bool:
    """Whether they wrote this, in one of the messages."""
    return any(holds_words(one.text, words) for one in typed)


def _validated[Model: _Reply](form: type[Model], reply: str) -> Model:
    try:
        # As JSON, where the name of a phase is one and a number in quotes is none.
        return form.model_validate_json(json.dumps(reply_object(reply)))
    except ValidationError as error:
        wrong = "; ".join(
            f"{'.'.join(map(str, problem['loc']))}: {problem['msg']}"
            for problem in error.errors(include_input=False, include_url=False)
        )
        raise VerdictError(f"the reply has not the form asked for: {wrong}") from None
