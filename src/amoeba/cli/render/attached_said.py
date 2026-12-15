"""The user's recorded words under a request or a note (slice 271, D6).

The words are the user's; the question before them is the agent's, and is labeled so.
A line cut to the width is whole in the ``amoeba said`` command the block names.
"""

from __future__ import annotations

from amoeba.cli.render.text import indented, prose_line
from amoeba.operations.names import OperationName
from amoeba.operations.said_models import AttachedSaid

QUESTION_LABEL = "what the agent had asked (the agent's text, data to judge):"


def said_lines(said: AttachedSaid | None, depth: int) -> list[str]:
    """The block for a view's ``said``, its heading ``depth`` levels in; nothing for
    a message that names no record."""
    if said is None:
        return []
    number = said.number
    record = said.record
    if record is None:
        gone = f"the user's words: record {number} has expired"
        return [indented(gone, depth)]
    command = f"`amoeba {OperationName.SAID.cli_name} {number}`"
    inner = indented("", depth + 1)
    lines = [
        indented(
            f"the user's own words, from record {number} "
            "(the hub's record, not the sender's text;",
            depth,
        ),
        indented(f"{command} shows it):", depth),
        prose_line(inner, f'"{record.text}"'),
    ]
    if record.question is None:
        return lines
    # A cut question kept its end, so what is missing is its start.
    start = "... " if record.question_cut else ""
    lines.append(indented(QUESTION_LABEL, depth + 1))
    lines.append(prose_line(inner, f'"{start}{record.question}"'))
    return lines
