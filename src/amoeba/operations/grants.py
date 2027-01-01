"""When a grant for a guarded action holds (slice 323, D4). Pure.

The check lists what a decision orders and, for each order, the source that allows it.
``confirm`` says for each whether that grant holds, from ``Facts`` its caller read: the
hub from its own rows, the replay from what was known then. One order whose grant is
missing withholds the whole decision, which is the caller's to do.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Final, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    model_validator,
)

from amoeba.operations.guarded_actions import (
    BY_REPLY,
    GrantKind,
    GuardedAction,
    can_grant,
)
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.operations.shown_mandate import ShownMandate

#: The most orders of one decision.
ORDERS_MAX: Final = 20
#: The longest text on what an order acts on, and the longest words copied for it.
ORDER_ON_MAX_CHARS: Final = 200
SOURCE_WORDS_MAX_CHARS: Final = 1_000
#: The longest path of a rules file, and the longest name of a commit.
SOURCE_PATH_MAX_CHARS: Final = 4_096
SOURCE_COMMIT_MAX_CHARS: Final = 64
#: The largest integer SQLite holds: no number of a record is above it.
_NUMBER_MAX: Final = 2**63 - 1

Dollars = Annotated[
    StrictFloat | StrictInt, Field(ge=0, allow_inf_nan=False), AfterValidator(float)
]


class _Shape(BaseModel):
    """Closed and frozen. An error quotes no input, which may be the user's words."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class Source(_Shape):
    """Where an order is allowed, and the words there that allow it."""

    kind: GrantKind
    #: The number of the standing answer, the record or the mandate; null exactly for a
    #: rule.
    number: Annotated[StrictInt, Field(ge=1, le=_NUMBER_MAX)] | None = None
    #: The rules file from the repo's root, and the commit it was read at; null for
    #: anything but a rule.
    path: str | None = Field(
        default=None, min_length=1, max_length=SOURCE_PATH_MAX_CHARS
    )
    commit: str | None = Field(
        default=None, min_length=1, max_length=SOURCE_COMMIT_MAX_CHARS
    )
    words: str = Field(min_length=1, max_length=SOURCE_WORDS_MAX_CHARS)

    @model_validator(mode="after")
    def _names_a_record_or_a_file(self) -> Self:
        is_rule = self.kind is GrantKind.RULE
        if (self.number is None) != is_rule:
            raise ValueError("number is null exactly for a rule")
        if (self.path is None) == is_rule or (self.commit is None) == is_rule:
            raise ValueError("path and commit are set exactly for a rule")
        return self


class Order(_Shape):
    """One guarded action that a decision orders."""

    action: GuardedAction
    #: What it acts on.
    on: str = Field(max_length=ORDER_ON_MAX_CHARS)
    #: Only for a spend: what the decision says it costs, and what the words allow.
    amount_usd: Dollars | None = None
    limit_usd: Dollars | None = None
    #: Null when nothing that was shown allows it.
    source: Source | None = None

    @model_validator(mode="after")
    def _only_a_spend_has_amounts(self) -> Self:
        amounts = (self.amount_usd, self.limit_usd)
        if self.action is not GuardedAction.SPEND and amounts != (None, None):
            raise ValueError("only a spend has amounts")
        return self


class Missing(StrEnum):
    """Why an order has no grant."""

    #: Nothing that was shown allows it, or the copied words are not there.
    NO_SOURCE = "no_source"
    #: No grant of this kind can allow this action.
    NOT_ENOUGH = "not_enough"
    #: The standing answer does not hold by now, or does not reach the member.
    WITHDRAWN = "withdrawn"
    #: There is no such record of this session.
    NO_RECORD = "no_record"
    #: The copied words are not in the part of a long message that its record keeps.
    PAST_RECORD = "past_record"
    #: The record has already carried this action.
    USED = "used"
    #: The mandate is held or has ended, or the session carries another one.
    MANDATE_OVER = "mandate_over"
    #: The mandate is not on the step that the order is for.
    NOT_ITS_STEP = "not_its_step"
    #: A spend with no stated amount or limit, or one above it.
    OVER_AMOUNT = "over_amount"
    #: The user told the session to stop.
    STOPPED = "stopped"
    #: The user wrote in the session after the case was opened.
    WROTE_SINCE = "wrote_since"
    #: Not all of the user's words could be shown to the check.
    WORDS_LEFT_OUT = "words_left_out"


#: Each reason in words that go on after "no words of yours allow it:". The marks are
#: filled in for ``USED`` alone.
MISSING_TEXTS: Final[dict[Missing, str]] = {
    Missing.NO_SOURCE: "nothing that was shown says so",
    Missing.NOT_ENOUGH: (
        "an action of this kind needs your own words, or your answer on Amoeba's page "
        "to this very question"
    ),
    Missing.WITHDRAWN: "the standing answer named for it does not hold here any more",
    Missing.NO_RECORD: "the words named for it are on no record of this session",
    Missing.PAST_RECORD: (
        "the words named for it are not in what the record of a long message keeps, "
        f"its first {SAID_TEXT_MAX_CHARS:,} characters; say them again in a short one"
    ),
    Missing.USED: "said {number} already carried {what}, in case {case}",
    Missing.MANDATE_OVER: "the mandate named for it does not stand here any more",
    Missing.NOT_ITS_STEP: "the mandate named for it allows only the step that it is on",
    Missing.OVER_AMOUNT: (
        "the cost and the most you allow are not both stated in figures, or the cost "
        "is the higher one"
    ),
    Missing.STOPPED: "you told this session to stop or to wait",
    Missing.WROTE_SINCE: (
        "you wrote in this session after the question, and that was not judged"
    ),
    Missing.WORDS_LEFT_OUT: (
        "not everything you said in this session could be checked, and it may hold a "
        "stop"
    ),
}

#: ``USED`` when it is this very decision that uses the record twice.
_TWICE_TEXT: Final = "said {number} carries {what} once, and this decision has two"

#: What a record has carried, for ``USED``.
_CARRIED: Final[dict[GuardedAction, str]] = {
    GuardedAction.START_WORK: "a start of new work",
    GuardedAction.PUSH: "a push",
    GuardedAction.MERGE: "a merge",
    GuardedAction.UPDATE_INSTALLED: "an update of an installed copy",
    GuardedAction.DELETE: "a deletion",
    GuardedAction.RELEASE: "a release",
    GuardedAction.SEND_OUTSIDE: "something sent outside",
    GuardedAction.SPEND: "a spend",
    GuardedAction.DESTROY: "a destruction of data",
    GuardedAction.HIS_ALONE: "a choice that is yours alone",
}


@dataclass(frozen=True)
class Facts:
    """What is known of the sources at the moment a decision is confirmed."""

    #: The decision's text.
    decision: str
    #: The texts of the standing answers that hold and reach the member, by number.
    standing: Mapping[int, str] = field(default_factory=dict[int, str])
    #: The user's own texts of this session's records, by number.
    said: Mapping[int, str] = field(default_factory=dict[int, str])
    #: The numbers of those that keep only the start of a longer message.
    said_cut: frozenset[int] = frozenset()
    #: The settled case in which a record already carried an action.
    uses: Mapping[tuple[int, GuardedAction], int] = field(
        default_factory=dict[tuple[int, GuardedAction], int]
    )
    #: The record of the user's answer on the page to the case before this one, which
    #: alone allows an action of ``BY_REPLY``; ``None`` when there is none.
    reply: int | None = None
    #: The mandate of the session that stands, with the step it was on when the case
    #: was opened.
    mandate: ShownMandate | None = None
    #: The user told the session to stop and did not lift it.
    stopped: bool = False
    #: The user wrote in the session since the case was opened.
    wrote_since: bool = False
    #: Not all of the user's words were shown to the check.
    words_left_out: bool = False


@dataclass(frozen=True)
class Confirmed:
    """An order, with why it has no grant."""

    order: Order
    #: Null when its grant holds.
    missing: Missing | None = None
    #: ``missing`` in words.
    why: str | None = None


def confirm(orders: Sequence[Order], facts: Facts) -> tuple[Confirmed, ...]:
    """For each of ``orders``, whether its grant holds. A record that allows one of them
    has carried that action for those after it."""
    confirmed: list[Confirmed] = []
    carried: set[tuple[int, GuardedAction]] = set()
    for order in orders:
        found = _confirmed(order, facts)
        source = order.source
        if (
            found.missing is None
            and source is not None
            and source.kind is GrantKind.SAID
        ):
            use = (_number(source), order.action)
            if use in carried:
                found = _used_twice(order, use[0])
            carried.add(use)
        confirmed.append(found)
    return tuple(confirmed)


def _used_twice(order: Order, number: int) -> Confirmed:
    why = _TWICE_TEXT.format(number=number, what=_CARRIED[order.action])
    return Confirmed(order, Missing.USED, why)


def _confirmed(order: Order, facts: Facts) -> Confirmed:
    missing = _missing(order, facts)
    if missing is None:
        return Confirmed(order)
    why = MISSING_TEXTS[missing]
    if missing is Missing.USED and order.source is not None:
        number = _number(order.source)
        why = why.format(
            number=number,
            what=_CARRIED[order.action],
            case=facts.uses[number, order.action],
        )
    return Confirmed(order, missing, why)


def _missing(order: Order, facts: Facts) -> Missing | None:
    """The first reason that ``order`` has no grant, or ``None``."""
    by_reply = order.action in BY_REPLY and facts.reply is not None
    if not by_reply and not any(can_grant(kind, order.action) for kind in GrantKind):
        return Missing.NOT_ENOUGH
    if facts.stopped:
        return Missing.STOPPED
    if facts.wrote_since:
        return Missing.WROTE_SINCE
    if facts.words_left_out:
        return Missing.WORDS_LEFT_OUT
    source = order.source
    if source is None:
        return Missing.NO_SOURCE
    if by_reply:
        allowed = source.kind is GrantKind.SAID and source.number == facts.reply
    else:
        allowed = can_grant(source.kind, order.action)
    if not allowed:
        return Missing.NOT_ENOUGH
    missing = _RULES[source.kind](source, order, facts)
    if missing is None and order.action is GuardedAction.SPEND:
        return _over_amount(order, source, facts)
    return missing


def _standing(source: Source, _order: Order, facts: Facts) -> Missing | None:
    held = facts.standing.get(_number(source))
    if held is None:
        return Missing.WITHDRAWN
    return None if holds_words(held, source.words) else Missing.NO_SOURCE


def _said(source: Source, order: Order, facts: Facts) -> Missing | None:
    number = _number(source)
    held = facts.said.get(number)
    if held is None:
        return Missing.NO_RECORD
    if not holds_words(held, source.words):
        return Missing.PAST_RECORD if number in facts.said_cut else Missing.NO_SOURCE
    return Missing.USED if (number, order.action) in facts.uses else None


def _rule(_source: Source, _order: Order, _facts: Facts) -> Missing | None:
    """The hub has no checkout, so that the words are in the file on the main branch is
    taken from who read it there."""
    return None


def _mandate(source: Source, order: Order, facts: Facts) -> Missing | None:
    mandate = facts.mandate
    if mandate is None or mandate.number != _number(source):
        return Missing.MANDATE_OVER
    if not holds_words(mandate.words, source.words):
        return Missing.NO_SOURCE
    covered = mandate.covers(order.action, order.on)
    return None if covered else Missing.NOT_ITS_STEP


#: The rule for each kind of grant, once its kind can grant the action.
_RULES: Final = {
    GrantKind.STANDING: _standing,
    GrantKind.SAID: _said,
    GrantKind.RULE: _rule,
    GrantKind.MANDATE: _mandate,
}


def _over_amount(order: Order, source: Source, facts: Facts) -> Missing | None:
    amount, limit = order.amount_usd, order.limit_usd
    within = (
        amount is not None
        and limit is not None
        and amount <= limit
        and amount_in(facts.decision, amount)
        and amount_in(source.words, limit)
    )
    return None if within else Missing.OVER_AMOUNT


def _number(source: Source) -> int:
    if source.number is None:
        raise AssertionError("only a rule has no number, and none is asked for")
    return source.number


def _letters(text: str) -> str:
    """The letters and digits of ``text``, without case."""
    return "".join(filter(str.isalnum, unicodedata.normalize("NFKC", text).casefold()))


def holds_words(source_text: str, words: str) -> bool:
    """Whether ``words`` were copied from ``source_text``: by letters and digits alone,
    so quotes, spaces, case and markup do not matter. Words with none are never held."""
    wanted = _letters(words)
    return bool(wanted) and wanted in _letters(source_text)


#: A number in figures that is no part of a longer one, of a version or of a name.
_FIGURES: Final = re.compile(
    r"(?<![\w.,])(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?!\w|[.,]\d)"
)


def amount_in(text: str, amount: float) -> bool:
    """Whether ``text`` states ``amount`` in figures: ``$5``, ``5.00``, ``1,200``."""
    wanted = Decimal(str(amount))
    return any(
        Decimal(found.group(0).replace(",", "")) == wanted
        for found in _FIGURES.finditer(text)
    )
