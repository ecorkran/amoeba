"""One record of ``activity`` as text (slice 384, D5): every field of it, whole.

A field keeps the name it has in ``-j``. A text is wrapped and never cut, except the
user's words a message names, which ``amoeba said`` has whole.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import cast

from pydantic import BaseModel

from amoeba.cli.render.attached_said import said_lines
from amoeba.cli.render.look_ups import look_up_lines
from amoeba.cli.render.said import record_text_lines
from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.text import (
    COLUMNS,
    NONE,
    SEPARATOR,
    TIME_FORMAT,
    indented,
    wrapped,
)
from amoeba.operations.activity_models import VIEW_OF_KIND, ActivityRecord
from amoeba.operations.case_models import LookUpView
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.said_models import AttachedSaid, SaidRecordView


def record_lines(record: ActivityRecord, paint: Painter) -> list[str]:
    head = SEPARATOR.join(
        part
        for part in (
            f"{record.kind}:{record.id}",
            None if record.member is None else record.member.name,
            None if record.machine is None else f"on {record.machine}",
            None if record.session is None else f"session {record.session}",
        )
        if part is not None
    )
    view = getattr(record, VIEW_OF_KIND[record.kind])
    body = (
        record_text_lines(view)
        if isinstance(view, SaidRecordView)
        else _fields(view, depth=1)
    )
    return [paint(head, Tone.HEADING), *body]


def _fields(view: BaseModel, depth: int) -> list[str]:
    """Each field that is set, on a line of its own."""
    lines: list[str] = []
    for name in type(view).model_fields:
        value = getattr(view, name)
        if value is not None:
            lines += _field(name.replace("_", " "), value, depth)
    return lines


def _field(label: str, value: object, depth: int) -> list[str]:
    match value:
        case AttachedSaid():
            return said_lines(value, depth)
        case MemberName():
            return _text(label, f"{value.name} ({value.id})", depth)
        case BaseModel():
            inner = _fields(value, depth + 1)
            if not inner:
                return _text(label, NONE, depth)
            return [indented(f"{label}:", depth), *inner]
        case tuple():
            # Texts share a line; models take a block each, and look-ups one for all.
            items = cast("tuple[object, ...]", value)
            look_ups = [item for item in items if isinstance(item, LookUpView)]
            if look_ups:
                return look_up_lines(look_ups, depth)
            models = [item for item in items if isinstance(item, BaseModel)]
            if models:
                return [line for item in models for line in _field(label, item, depth)]
            return _text(label, ", ".join(str(item) for item in items), depth)
        case datetime():
            return _text(label, f"{value.astimezone(UTC):{TIME_FORMAT}} UTC", depth)
        case _:
            return _text(label, str(value), depth)


def _text(label: str, text: str, depth: int) -> list[str]:
    """``label: text``, or the label and the text below it when it is long."""
    if not text:
        return []
    line = indented(f"{label}: {text}", depth)
    if len(line) <= COLUMNS and len(text.splitlines()) == 1:
        return [line]
    return [indented(f"{label}:", depth), *wrapped(text, depth + 1)]
