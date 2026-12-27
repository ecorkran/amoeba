"""Text of the store as a terminal may show it (slice 384).

A text can hold control characters, and a terminal would obey them: move the cursor,
clear the screen, set its title. They are written out here instead.
"""

from __future__ import annotations

import unicodedata
from typing import cast

from pydantic import BaseModel


def printable(text: str) -> str:
    """``text`` with each control character but whitespace written out: ``\\x1b``."""
    return "".join(
        f"\\x{ord(char):02x}"
        if unicodedata.category(char) == "Cc" and not char.isspace()
        else char
        for char in text
    )


def printable_model[Model: BaseModel](model: Model) -> Model:
    """``model`` with every text in it made :func:`printable`."""
    return type(model).model_validate(_printable_value(model.model_dump()))


def _printable_value(value: object) -> object:
    match value:
        case str():
            return printable(value)
        case dict():
            fields = cast("dict[str, object]", value)
            return {key: _printable_value(each) for key, each in fields.items()}
        case tuple():
            items = cast("tuple[object, ...]", value)
            return tuple(_printable_value(each) for each in items)
        case _:
            return value
