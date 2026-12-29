"""What the judge looked at, in the record of a case (slice 322, UI Specifications)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

from amoeba.cli.render.text import COLUMNS, indented, wrapped
from amoeba.look_ups.models import one_line
from amoeba.operations.case_models import LookUpView

_HEADING: Final = "looked at:"
#: The column a number and the space after it take; the rest is set in below it.
_NUMBER_WIDTH: Final = 3


def look_up_lines(look_ups: Sequence[LookUpView], depth: int) -> list[str]:
    """Each look-up by its number: what was asked, how it went, and its answer."""
    lines = [indented(_HEADING, depth)]
    for look_up in look_ups:
        asked = f"{one_line(look_up.name, look_up.arguments)} ({_went(look_up)})"
        first, *others = _set_in(asked, depth + 1)
        number = indented(str(look_up.number), depth + 1)
        lines.append(number + first[len(number) :])
        lines += [*others, *_set_in(look_up.answer, depth + 1)]
    return lines


def _went(look_up: LookUpView) -> str:
    if look_up.seconds is None:
        return "did not finish"
    said = [f"{look_up.seconds:.1f} s"]
    if not look_up.known:
        said.insert(0, "unknown")
    if look_up.cut:
        said.append("cut")
    return ", ".join(said)


def _set_in(text: str, depth: int) -> list[str]:
    """``text`` wrapped, below where the number ends."""
    lines = wrapped(text, depth, COLUMNS - _NUMBER_WIDTH)
    return [" " * _NUMBER_WIDTH + line if line else line for line in lines]
