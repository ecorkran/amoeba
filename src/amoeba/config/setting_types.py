"""The types of the settings a person writes: a rules path, which rules a run reads, a
Squadron model alias (slice 320, D1), what runs the judge.

``user_config`` and ``answering.settings`` are both made from them. The check on an
alias is Squadron's own, so this module imports ``upstream.squadron.launch`` and nothing
else of ours.
"""

from __future__ import annotations

from enum import StrEnum
from functools import partial
from typing import Annotated, Final

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    StrictStr,
    StringConstraints,
)

from amoeba.upstream.squadron.launch import param_problem


class JudgeRuntime(StrEnum):
    """What runs the judge of an agent's hand-offs (slice 322, D6)."""

    CLAUDE_CODE = "claude_code"


#: The only wildcard in a rules entry or a plan file pattern.
GLOB_WILDCARD: Final = "*"


def validate_repo_relative_path(entry: str, *, glob_allowed: bool) -> str:
    """The entry, when it names a file inside a repository.

    The one definition of the rule for every repo-relative path the system
    accepts: a ``rules_paths`` entry (a ``*`` is allowed in the last segment)
    and a program concept path (no wildcard at all).

    Args:
        entry: The path, already stripped.
        glob_allowed: Whether ``*`` may appear in the last segment.

    Raises:
        ValueError: The entry is absolute, has a ``..`` segment, names a
            directory, or has a ``*`` where none is allowed.
    """
    segments = entry.split("/")
    if entry.startswith("/"):
        raise ValueError("must be relative to the repository, not absolute")
    if ".." in segments:
        raise ValueError("must not contain a `..` segment")
    if not segments[-1]:
        raise ValueError("must name a file, not a directory")
    if not glob_allowed and GLOB_WILDCARD in entry:
        raise ValueError(f"must not contain `{GLOB_WILDCARD}`")
    if any(GLOB_WILDCARD in segment for segment in segments[:-1]):
        raise ValueError(f"`{GLOB_WILDCARD}` is allowed in the last segment only")
    return entry


#: One ``rules_paths`` entry: stripped, non-blank, relative, contained (slice 143, D10).
RulesPath = Annotated[
    StrictStr,
    StringConstraints(strip_whitespace=True, min_length=1),
    AfterValidator(partial(validate_repo_relative_path, glob_allowed=True)),
]


class RulesChoice(BaseModel):
    """Which rules files a run reads, and whether a missing entry is an error.

    A member that names rules gets its own entries with ``optional`` false: an entry
    matching nothing fails the selection. A member on the config default gets the
    config's entries with ``optional`` true: an entry matching nothing is skipped
    (slice 229, D7, D8).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Repo-relative rules files read at the target commit; ``*`` in the last segment
    #: only. A named choice may be empty (no rules).
    entries: tuple[RulesPath, ...]
    optional: bool


def _checked_model_alias(alias: str) -> str:
    """The alias, when Squadron would not split it as a ``-p`` value.

    Raises:
        ValueError: it contains a ``,`` (the same refusal ``build_argv`` makes).
    """
    problem = param_problem("model", alias)
    if problem is not None:
        raise ValueError(problem)
    return alias


#: A Squadron model alias: stripped, non-blank, no ``,`` (slice 144, D12).
ModelAlias = Annotated[
    StrictStr,
    StringConstraints(strip_whitespace=True, min_length=1),
    AfterValidator(_checked_model_alias),
]
