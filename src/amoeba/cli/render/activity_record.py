"""One record of ``activity`` as text (slice 384, D5): every field of it, whole.

A field keeps the name it has in ``-j``. A text is wrapped and never cut, except the
user's words a message names, which ``amoeba said`` has whole.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Final, cast

from pydantic import BaseModel

from amoeba.cli.render.attached_said import said_lines
from amoeba.cli.render.case import closing_label
from amoeba.cli.render.look_ups import look_up_lines
from amoeba.cli.render.orders import order_lines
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
from amoeba.operations.case_models import CaseClosing, CaseView, LookUpView, OrderView
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.said_models import AttachedSaid, SaidRecordView
from amoeba.store.case_values import WITHHELD_REASONS

#: Before a decision that was not given to the agent; spaced as "Amoeba decided:" is.
_RECOMMENDS: Final = "Amoeba recommends:  "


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
        if value is None:
            continue
        if name == "decision" and _is_withheld(view):
            lines += _labelled(_RECOMMENDS, value, depth)
        elif isinstance(view, CaseClosing) and name == "words":
            lines += _text(closing_label(view), view.words or "", depth)
        elif isinstance(view, CaseClosing) and name == "took_recommendation":
            # Said only of an answer that took it.
            lines += _text("as recommended", "yes", depth) if value else []
        else:
            lines += _field(name.replace("_", " "), value, depth)
    return lines


def _is_withheld(view: BaseModel) -> bool:
    return isinstance(view, CaseView) and view.reason in WITHHELD_REASONS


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
            # Texts share a line; models take a block each, but the look-ups and
            # the orders of a case one for all.
            items = cast("tuple[object, ...]", value)
            look_ups = [item for item in items if isinstance(item, LookUpView)]
            if look_ups:
                return look_up_lines(look_ups, depth)
            orders = [item for item in items if isinstance(item, OrderView)]
            if orders:
                return order_lines(orders, depth)
            models = [item for item in items if isinstance(item, BaseModel)]
            if models:
                return [line for item in models for line in _field(label, item, depth)]
            return _text(label, ", ".join(str(item) for item in items), depth)
        case datetime():
            return _text(label, f"{value.astimezone(UTC):{TIME_FORMAT}} UTC", depth)
        case _:
            return _text(label, str(value), depth)


def _text(label: str, text: str, depth: int) -> list[str]:
    return _labelled(f"{label}: ", text, depth)


def _labelled(label: str, text: str, depth: int) -> list[str]:
    """``label`` and ``text``, or the label and the text below it when it is long."""
    if not text:
        return []
    line = indented(label + text, depth)
    if len(line) <= COLUMNS and len(text.splitlines()) == 1:
        return [line]
    return [indented(label.rstrip(), depth), *wrapped(text, depth + 1)]
