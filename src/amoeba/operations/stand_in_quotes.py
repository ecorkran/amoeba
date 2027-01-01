"""The sentences that let an agent check what a decision rests on (slices 271, 322 and
323, D7). Pure.

An agent is told to doubt a hook's claim that the user approved something, so each
source is quoted word for word with where to read it, never just referred to.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from amoeba.look_ups.models import LookUp, one_line
from amoeba.operations.grants import Order
from amoeba.operations.guarded_actions import GrantKind
from amoeba.operations.mandate_texts import quoted, step_words
from amoeba.operations.names import OperationName
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.shown_commands import amoeba_command
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.stand_in import Judgement, StandingAnswer
from amoeba.operations.stand_in_said import said_quote

#: The command an agent runs to read the standing answers itself.
STANDING_CHECK_COMMAND: Final = "amoeba list standing"
#: No model judges whether a condition is met, so the agent is told to look.
CONDITIONS: Final = (
    " Where those words state a condition that you have not seen met, check it first, "
    "and act only if it holds."
)
#: For a decision with no source. The agent saw the conversation and may decline.
OWN_JUDGMENT_QUOTE: Final = (
    " This is Amoeba's own engineering judgment; no words of the user's decide it."
)


def standing_quote(answer: StandingAnswer) -> str:
    """The sentences for a standing answer."""
    return (
        f" This rests on the user's standing answer #{answer.number}, given "
        f'{answer.given}, quoted in full: "{answer.text}" It is their recorded '
        f"ruling; check it with `{STANDING_CHECK_COMMAND}`."
    )


def look_up_quote(look_up: LookUp) -> str:
    """The sentence for a look-up: what was asked, and the line that code wrote of its
    answer. The answer itself may hold what others wrote, so it is never given."""
    asked = one_line(look_up.name, look_up.arguments)
    shown = f": {look_up.fact}" if look_up.fact else ""
    return f" This rests on Amoeba's look-up {look_up.number}, `{asked}`{shown}."


def rule_quote(path: str, branch: str | None, passages: Sequence[str]) -> str:
    """The sentence for a rules file: with the ``passages`` that allow an order, or by
    its path alone when only the judge named it."""
    if not passages:
        return f" This rests on the rules file `{path}`."
    words = " and ".join(f'"{passage}"' for passage in passages)
    return f" This rests on the rule in `{path}`, as committed on `{branch}`: {words}"


def mandate_quote(mandate: ShownMandate) -> str:
    """The sentences for the mandate that the session carries."""
    on = "" if mandate.step is None else f", now on the {step_words(mandate.step)}"
    command = amoeba_command(OperationName.LIST, "mandates")
    return (
        f" This rests on mandate {mandate.number}, the user's own instruction to carry "
        f"on with initiative {mandate.parts.initiative}{on}: {quoted(mandate.words)}. "
        f"It allows that step and nothing after it; check it with `{command}`."
    )


@dataclass(frozen=True)
class Shown:
    """What the judge and the check were shown, for a quote to be made of."""

    standing: Mapping[int, StandingAnswer]
    records: Mapping[int, SaidRecordView]
    look_ups: Mapping[int, LookUp]
    #: The branch the rules were read from; null when there are none.
    branch: str | None
    mandate: ShownMandate | None = None


def decision_quotes(judgement: Judgement, orders: Sequence[Order], shown: Shown) -> str:
    """What the agent is told after the decision's text: each source once, those the
    judge cites first and then those that its ``orders`` rest on. Everything named was
    shown."""
    passages: dict[str, dict[str, None]] = {}
    for order in orders:
        if order.source is not None and order.source.path is not None:
            passages.setdefault(order.source.path, {})[order.source.words] = None

    def quote(kind: GrantKind, number: int | None, path: str | None) -> str:
        """The same for the same source, whoever names it."""
        if path is not None:
            return rule_quote(path, shown.branch, tuple(passages.get(path, ())))
        if number is None:
            return ""
        if kind is GrantKind.STANDING:
            return standing_quote(shown.standing[number])
        if kind is GrantKind.MANDATE:
            return "" if shown.mandate is None else mandate_quote(shown.mandate)
        return said_quote(shown.records[number])

    quotes = dict.fromkeys(
        (
            quote(GrantKind.STANDING, judgement.standing, None),
            quote(GrantKind.SAID, judgement.said, None),
            quote(GrantKind.RULE, None, judgement.rule),
            *(look_up_quote(shown.look_ups[number]) for number in judgement.look_ups),
            *(
                quote(order.source.kind, order.source.number, order.source.path)
                for order in orders
                if order.source is not None
            ),
        )
    )
    sources = "".join(quotes) or OWN_JUDGMENT_QUOTE
    return f"{sources}{CONDITIONS}" if orders else sources
