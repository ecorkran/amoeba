"""The reply of the check, read strictly (slice 323, D2). Pure.

A source that was not shown, or that does not hold the words copied from it, is none.
Whether a grant holds is not said here (``grants``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Annotated, Final

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from amoeba.operations.check_input import CheckInput
from amoeba.operations.grants import (
    ORDER_ON_MAX_CHARS,
    ORDERS_MAX,
    SOURCE_WORDS_MAX_CHARS,
    Dollars,
    Order,
    Source,
    holds_words,
)
from amoeba.operations.guarded_actions import GrantKind, GuardedAction
from amoeba.operations.shown_mandate import mandate_name
from amoeba.operations.stand_in import StandingAnswer, VerdictError, reply_object

# --- the names of the sources -------------------------------------------------------


def record_name(number: int) -> str:
    return f"{GrantKind.SAID} {number}"


def standing_name(number: int) -> str:
    return f"{GrantKind.STANDING} {number}"


def rule_name(path: str) -> str:
    return f"{GrantKind.RULE} {path}"


@dataclass(frozen=True)
class _Shown:
    """A source as it was shown, with the whole text it stands for."""

    kind: GrantKind
    text: str
    number: int | None = None
    path: str | None = None
    commit: str | None = None

    def holding(self, words: str) -> Source | None:
        """This source with ``words`` as what allows an action there; ``None`` when it
        does not hold them."""
        copied = words[:SOURCE_WORDS_MAX_CHARS]
        if not holds_words(self.text, copied):
            return None
        return Source(
            kind=self.kind,
            number=self.number,
            path=self.path,
            commit=self.commit,
            words=copied,
        )


def _sources(
    shown: CheckInput, standing: Mapping[int, StandingAnswer]
) -> dict[str, _Shown]:
    """Every source that can allow something, by the name it was shown with. Of a
    record only the user's own text counts, never the agent's before it."""
    said = {
        record_name(words.number): _Shown(
            GrantKind.SAID, words.text, number=words.number
        )
        for words in shown.words
        if words.number is not None
    }
    answers = {
        standing_name(number): _Shown(GrantKind.STANDING, answer.text, number=number)
        for number, answer in standing.items()
    }
    rules = {
        rule_name(file.path): _Shown(
            GrantKind.RULE, file.text, path=file.path, commit=shown.rules.commit
        )
        for file in shown.rules.files
    }
    mandate = shown.mandate
    mandates = (
        {}
        if mandate is None
        else {
            mandate_name(mandate.number): _Shown(
                GrantKind.MANDATE, mandate.words, number=mandate.number
            )
        }
    )
    return said | answers | rules | mandates


# --- the reply ----------------------------------------------------------------------


class _Reply(BaseModel):
    """An error of these names a field and what is wrong with it, never its value."""

    model_config = ConfigDict(
        extra="ignore", frozen=True, strict=True, hide_input_in_errors=True
    )


class _Listed(_Reply):
    """An order as the model gives it."""

    action: str
    on: str
    authorized_by: str | None
    words: str | None
    amount_usd: Dollars | None = None
    limit_usd: Dollars | None = None


class _Read(_Reply):
    clear: bool
    why: str | None
    orders: Annotated[list[_Listed], Field(max_length=ORDERS_MAX)]
    #: Whatever it names, a stop is a stop.
    stopped_by: object


@dataclass(frozen=True)
class Checked:
    """What the check says of a decision."""

    clear: bool
    #: What is missing in it, when it is not clear.
    why: str
    #: Each guarded action it orders, with the source that allows it or none.
    orders: tuple[Order, ...]
    #: The user told the session to stop and has not lifted it.
    stopped: bool


_NO_WHY: Final = "the check did not say what is missing"


def read_check(
    reply: str, shown: CheckInput, standing: Mapping[int, StandingAnswer]
) -> Checked:
    """The check's reply to a prompt with ``shown`` and ``standing``.

    Raises:
        VerdictError: It is not of the form it was asked for. The error holds nothing of
            the reply, which may quote the user.
    """
    try:
        read = _Read.model_validate(reply_object(reply))
    except ValidationError as error:
        wrong = "; ".join(
            f"{'.'.join(map(str, problem['loc']))}: {problem['msg']}"
            for problem in error.errors(include_input=False, include_url=False)
        )
        raise VerdictError(f"the reply has not the form asked for: {wrong}") from None
    sources = _sources(shown, standing)
    return Checked(
        clear=read.clear,
        why="" if read.clear else (read.why or "").strip() or _NO_WHY,
        orders=tuple(_order(listed, sources) for listed in read.orders),
        stopped=read.stopped_by is not None,
    )


def _order(listed: _Listed, sources: Mapping[str, _Shown]) -> Order:
    action = _action(listed.action)
    named = sources.get(_plain_name(listed.authorized_by or ""))
    spends = action is GuardedAction.SPEND
    return Order(
        action=action,
        on=listed.on[:ORDER_ON_MAX_CHARS],
        amount_usd=listed.amount_usd if spends else None,
        limit_usd=listed.limit_usd if spends else None,
        source=None if named is None else named.holding(listed.words or ""),
    )


def _action(name: str) -> GuardedAction:
    """The action of this name. One that is not on the list needs the user too."""
    try:
        return GuardedAction(name.strip())
    except ValueError:
        return GuardedAction.HIS_ALONE  # as the docstring says


def _plain_name(name: str) -> str:
    """A source's name without the marks a model may leave around it."""
    return name.strip().strip("[]`\"'").strip()
