"""The commands the text output tells a person to run, each defined once.

Every command here is complete except for what only the person has: the answer or the
reason is a quoted ``"<...>"`` placeholder, and a project name is the bare word
``NAME``. Built from ``OperationName.cli_name`` so a renamed command changes in one
place.
"""

from __future__ import annotations

import shlex
from typing import Final

from amoeba.operations.list_view import ListSubject
from amoeba.operations.names import OperationName
from amoeba.operations.shown_commands import (
    ALL_FLAG,
    JSON_FLAG,
    amoeba_command,
    status_command,
)

CF_INIT_COMMAND: Final = "cf init"


def add_project_command() -> str:
    """``add`` aimed at a named Context Forge project, for a directory with none."""
    return amoeba_command(OperationName.ADD, "--project", "NAME")


def rm_member_command() -> str:
    """``rm`` aimed at a named member, for a directory with no project."""
    return amoeba_command(OperationName.RM, "NAME")


def clear_concept_command(program: str) -> str:
    return amoeba_command(
        OperationName.RM, "--concept", "--program", shlex.quote(program)
    )


def name_member_command(project_id: str) -> str:
    """``add`` giving a member that is named by its id a name."""
    return amoeba_command(
        OperationName.ADD, "--project", shlex.quote(project_id), "--name", "NAME"
    )


def list_command(subject: ListSubject | None = None, *, as_json: bool = False) -> str:
    words = [*([] if subject is None else [subject]), *([JSON_FLAG] if as_json else [])]
    return amoeba_command(OperationName.LIST, *words)


THROUGH_FLAG: Final = "--through"
CASES_THROUGH_FLAG: Final = "--cases-through"


def mark_read_command(through: int | None, cases_through: int | None) -> str:
    """``mark-read`` with the numbers there are; the caller has at least one."""
    given = ((THROUGH_FLAG, through), (CASES_THROUGH_FLAG, cases_through))
    words = [
        word
        for flag, number in given
        if number is not None
        for word in (flag, str(number))
    ]
    return amoeba_command(OperationName.MARK_READ, *words)


#: The line under a ``status`` table that cut a cell short (269 D1).
CUT_TEXT_NOTE: Final = f"Cut text is whole in: {status_command(as_json=True)}"
#: The ``-j`` documents that hold what a table leaves out.
MEMBERS_JSON_COMMAND: Final = list_command(ListSubject.MEMBERS, as_json=True)
RULES_JSON_COMMAND: Final = list_command(ListSubject.RULES, as_json=True)
STANDING_JSON_COMMAND: Final = amoeba_command(
    OperationName.LIST, ListSubject.STANDING, ALL_FLAG, JSON_FLAG
)
SETTLED_JSON_COMMAND: Final = amoeba_command(OperationName.LIST, ALL_FLAG, JSON_FLAG)
#: What to run when the working directory is no Context Forge project.
NOT_A_PROJECT_FIXES: Final = (CF_INIT_COMMAND, add_project_command())
