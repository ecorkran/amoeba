"""What a decision orders, in the record of a case (slice 323, UI Specifications)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

from amoeba.cli.render.text import COLUMNS, indented, one_line, wrapped
from amoeba.operations.case_models import GrantView, OrderView
from amoeba.store.case_values import BasisKind

_HEADING: Final = "orders:"
#: What each kind of grant is called, before its number or its path.
_GRANT_WORDS: Final = {
    BasisKind.STANDING: "standing answer",
    BasisKind.SAID: "your words in said",
    BasisKind.RULE: "the rules file",
    BasisKind.MANDATE: "mandate",
}
_NOT_ALLOWED: Final = "no words of yours allow it: "
#: How far the line on what allows an order is set in below the order.
_SET_IN: Final = "   "


def order_lines(orders: Sequence[OrderView], depth: int) -> list[str]:
    """Each order: the action and what it acts on, then what allows it or why nothing
    does."""
    lines = [indented(_HEADING, depth)]
    for order in orders:
        lines += wrapped(_ordered(order), depth + 1)
        why = (
            _allowed(order.grant) if order.missing is None else _refused(order.missing)
        )
        lines += [
            _SET_IN + line for line in wrapped(why, depth + 1, COLUMNS - len(_SET_IN))
        ]
    return lines


def _ordered(order: OrderView) -> str:
    amounts = [
        f"{words}${amount:,.2f}"
        for words, amount in (("", order.amount_usd), ("at most ", order.limit_usd))
        if amount is not None
    ]
    told = f"{order.action.replace('_', ' ')}: {one_line(order.on)}"
    return f"{told} ({', '.join(amounts)})" if amounts else told


def _refused(missing: str) -> str:
    return _NOT_ALLOWED + one_line(missing)


def _allowed(grant: GrantView | None) -> str:
    if grant is None:
        raise AssertionError("an order with no grant says why it has none")
    source = grant.path if grant.kind is BasisKind.RULE else grant.number
    named = f"{_GRANT_WORDS[grant.kind]} {source}"
    if grant.commit is not None:
        named += f" at {grant.commit}"
    return f'allowed by {named}: "{one_line(grant.words)}"'
