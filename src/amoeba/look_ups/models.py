"""The shapes of the judge's look-ups (slice 322, D1, D2, D8). A leaf: the hub's steps
and the store take these, so nothing of Amoeba is imported here.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Final

from pydantic import BaseModel, ConfigDict, Field, JsonValue

#: The name Claude Code knows the look-ups' server by.
MCP_SERVER_NAME: Final = "look_ups"
#: The variable of the server's environment that holds its ``LookUpSources``.
SOURCES_VARIABLE: Final = "AMOEBA_LOOK_UPS"

#: The most look-ups of one judgement. The server's other limits are in ``table``.
LOOK_UPS_MAX: Final = 20
#: The server's answer when there are no look-ups left, or no time for one. It has no
#: header, and is no look-up.
NO_MORE: Final = "no more look-ups; answer with what you have"
#: The most of an answer that a case keeps.
KEPT_ANSWER_MAX_CHARS: Final = 2_000
#: The longest ``fact``.
FACT_MAX_CHARS: Final = 200
#: The longest ``one_line``.
ONE_LINE_MAX_CHARS: Final = 200


class LookUpName(StrEnum):
    READ_FILE = "read_file"
    SEARCH_FILES = "search_files"
    LIST_FILES = "list_files"
    GIT_HISTORY = "git_history"
    GIT_COMMIT = "git_commit"
    GIT_BRANCHES = "git_branches"
    GIT_TAGS = "git_tags"
    REMOTE_REFS = "remote_refs"
    PULL_REQUEST = "pull_request"
    ISSUE = "issue"
    CI_RUNS = "ci_runs"
    GITHUB_RELEASES = "github_releases"
    PUBLISHED = "published"
    PLAN = "plan"
    RUNS = "runs"
    AMOEBA_RECORD = "amoeba_record"


def tool_name(name: str) -> str:
    """What Claude Code calls the tool ``name`` of the look-ups' server; ``*`` for all
    of them."""
    return f"mcp__{MCP_SERVER_NAME}__{name}"


class _Shape(BaseModel):
    """Closed and frozen. An error quotes no input: an answer may be private."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class LookUp(_Shape):
    """One look-up of a judgement, as its case keeps it."""

    number: Annotated[int, Field(ge=1, le=LOOK_UPS_MAX)]
    name: LookUpName
    #: As the model gave them, so one that names no repo is of the session's own.
    arguments: dict[str, JsonValue]
    #: False when it could not be told, or not all of it.
    known: bool
    #: One line that code wrote; empty when the look-up gave none.
    fact: str = Field(max_length=FACT_MAX_CHARS)
    answer: str = Field(max_length=KEPT_ANSWER_MAX_CHARS)
    #: Whether the model or the case has less than the whole answer.
    cut: bool
    #: Null when it did not finish.
    seconds: Annotated[float, Field(ge=0, allow_inf_nan=False)] | None


class LookUpHeader(_Shape):
    """The first line of an answer, as JSON. The server writes it, and what was looked
    up is read back from it."""

    look_up: Annotated[int, Field(ge=1, le=LOOK_UPS_MAX)]
    known: bool
    cut: bool
    seconds: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    fact: str = Field(max_length=FACT_MAX_CHARS)


def one_line(name: LookUpName, arguments: Mapping[str, JsonValue]) -> str:
    """A look-up's name and its arguments' values, cut to one short line."""
    values = [str(value) for value in arguments.values() if value is not None]
    line = " ".join(" ".join([name.value, *values]).split())
    if len(line) <= ONE_LINE_MAX_CHARS:
        return line
    return line[: ONE_LINE_MAX_CHARS - 1] + "…"


def standing_fact(number: int) -> str:
    """The ``fact`` of an answer that gives a standing answer whole. By it a citation of
    that answer is checked."""
    return f"standing answer #{number}, in full"


class LookUpRepo(_Shape):
    """A repo the judge may look at."""

    name: str
    #: Context Forge's id of the project; null with no checkout on this machine.
    project_id: str | None
    #: Where the checkout is, as the judge is told; null when there is none here.
    path: str | None
    #: Where it is read. The same as ``path`` but in the replay.
    place: str | None


class StandingText(_Shape):
    """A standing answer that the judge's prompt had no room for."""

    number: int
    text: str
    #: Whether ``text`` is only its beginning.
    cut: bool = False


class LookUpSources(_Shape):
    """All that the server may look at, for one judgement."""

    #: The session's own first; empty when its directory is in no member's repo.
    repos: tuple[LookUpRepo, ...]
    standing: tuple[StandingText, ...] = ()
    #: No look-up starts after this, in seconds since 1970. Null until the call is made.
    until: float | None = None
    #: False in the replay: only files and git, as they stood then, can be asked.
    live: bool = True
    #: What cannot be known of the repo as it stood then.
    not_known: tuple[str, ...] = ()
    #: Look-ups whose answers are known already, by name and arguments.
    recorded: tuple[LookUp, ...] = ()
    #: The registries' addresses.
    pypi: str
    npm: str


@dataclass(frozen=True)
class Found:
    """A look-up's answer."""

    text: str
    #: What it shows, written by code from numbers, states, dates and the names of
    #: files, branches, tags and packages. No text that others wrote.
    fact: str
    #: False when one of several things could not be told.
    known: bool = True
    #: Whether a line of it was shortened.
    cut: bool = False


class NotKnown(Exception):
    """The look-up cannot tell; ``why`` is a text of its own, with nothing in it that a
    program printed."""

    def __init__(self, why: str) -> None:
        super().__init__(why)
        self.why = why


class NotValid(NotKnown):
    """An argument that the look-up cannot take; ``why`` says what is wrong with it."""
