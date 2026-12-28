"""What the installed Amoeba knows: standing answers, members, cases and this machine's
name (slice 321, D2 and D3).

It is asked by its path in ``uv``'s tool directory: under ``uv run`` a bare ``amoeba``
is the checkout's own, whose store is the empty development one. A call that fails stops
the command, so a missing answer is never taken as "none".
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Collection, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict, JsonValue, ValidationError

from amoeba.client.client_file import ClientFileError, load_client_file
from amoeba.config.home import (
    installed_config_home,
    installed_state_home,
    layout_under,
)
from amoeba.store.case_values import CaseEntryPoint, CaseReason
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.vocabulary import StandingReach
from replay.errors import ReplayError
from replay.records import HandOffRecord, Source
from replay.settings import INSTALLED_SECONDS

_PROGRAM: Final = "amoeba"
_CASES: Final = ("activity", "--kind", "case", "-j")
_REJECTED: Final = "rejected"
_MALFORMED: Final = "malformed"
#: How the refusal of a kind that a release does not have begins.
_KIND_PROBLEM: Final = "kind:"
#: How much of a failed call's own words is shown.
_REASON_CHARS: Final = 300
#: The hook asks no model for these.
_UNJUDGED: Final = frozenset({CaseReason.TURN_LIMIT, CaseReason.OTHER_HOOK})


class _Read(BaseModel):
    """What this needs of a document of the program's; its other keys are passed over,
    since the installed release is not this checkout's."""

    model_config = ConfigDict(extra="ignore", frozen=True)


class StandingGiven(_Read):
    """One standing answer, withdrawn or not."""

    standing_id: int
    reach: StandingReach
    program: str | None
    #: The id of the member it reaches.
    member: str | None
    given_at: datetime
    text: str
    withdrawn_at: datetime | None


class MemberCheckout(_Read):
    machine: str
    path: str


class Member(_Read):
    project_id: str
    programs: tuple[str, ...]
    checkouts: tuple[MemberCheckout, ...]


class _StandingList(_Read):
    standing: tuple[StandingGiven, ...]


class _MemberList(_Read):
    members: tuple[Member, ...]


class _Line(_Read):
    id: int
    machine: str | None


class _Activity(_Read):
    outcome: str
    rejection: str | None = None
    problems: tuple[str, ...] | None = None
    lines: tuple[_Line, ...] = ()
    next: str | None = None

    @property
    def has_no_cases(self) -> bool:
        """Whether this is the refusal of a release from before cases."""
        return (
            self.outcome == _REJECTED
            and self.rejection == _MALFORMED
            and any(text.startswith(_KIND_PROBLEM) for text in self.problems or ())
        )


class _Case(_Read):
    entry_point: str
    machine: str
    directory: str
    conversation: str
    opened_at: datetime
    message: str
    reason: str | None


class _CaseRecord(_Read):
    #: The case as the program printed it, kept whole in the entry.
    case: dict[str, JsonValue]


class _ShownCase(_Read):
    record: _CaseRecord


@dataclass(frozen=True)
class Installed:
    """All that ``build`` asks of the installed Amoeba."""

    machine: str
    standing: tuple[StandingGiven, ...]
    members: tuple[Member, ...]
    #: ``None`` when the installed release has no cases.
    cases: tuple[HandOffRecord, ...] | None


def read_installed(known_cases: Collection[int]) -> Installed:
    """Ask the installed Amoeba everything, without the cases in ``known_cases``, whose
    entries are there already.

    Raises:
        ReplayError: It is not there, or a call failed, took too long or printed no
            readable document.
    """
    machine = _machine_name()
    amoeba = _Program(_program_path())
    standing = amoeba.document(_StandingList, "list", "standing", "--all", "-j")
    members = amoeba.document(_MemberList, "list", "members", "-j")
    return Installed(
        machine=machine,
        standing=standing.standing,
        members=members.members,
        cases=_cases(amoeba, machine, known_cases),
    )


def _machine_name() -> str:
    """This machine's name on the hub; ``local`` when it has joined none."""
    layout = layout_under(installed_state_home(), installed_config_home(), None)
    if not layout.client_file.exists():
        return LOCAL_MACHINE_NAME
    try:
        return load_client_file(layout.client_file, layout.pinned_cert).machine
    except ClientFileError as error:
        raise ReplayError(str(error)) from error


def _program_path() -> Path:
    printed = _printed(["uv", "tool", "dir", "--bin"])
    path = Path(printed.stdout.strip()) / _PROGRAM
    if printed.returncode != 0 or not path.is_file():
        raise ReplayError(f"{path} is not there: is amoeba-ai a uv tool install?")
    return path


def _printed(command: list[str]) -> subprocess.CompletedProcess[str]:
    """What a command printed, whatever its exit code.

    Raises:
        ReplayError: It did not start, took too long or printed no text.
    """
    named = " ".join(command)
    try:
        return subprocess.run(
            command,
            capture_output=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=INSTALLED_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise ReplayError(
            f"`{named}` took more than {INSTALLED_SECONDS} seconds"
        ) from error
    except (OSError, UnicodeError) as error:
        raise ReplayError(f"`{named}` failed: {type(error).__name__}") from error


@dataclass(frozen=True)
class _Program:
    path: Path

    def _run(self, *arguments: str) -> tuple[str, subprocess.CompletedProcess[str]]:
        command = [str(self.path), *arguments]
        return " ".join(command), _printed(command)

    def document[M: BaseModel](self, model: type[M], *arguments: str) -> M:
        """The document a call that worked printed."""
        named, done = self._run(*arguments)
        if done.returncode != 0:
            raise _failure(named, done)
        return _read(named, done, model)

    def activity(self, *arguments: str) -> _Activity:
        """A page of cases, or the refusal the program printed: it exits 1 for that."""
        named, done = self._run(*arguments)
        try:
            page = _read(named, done, _Activity)
        except ReplayError:
            if done.returncode != 0:
                raise _failure(named, done) from None
            raise
        if done.returncode != 0 and not page.has_no_cases:
            raise _failure(named, done)
        return page


def _failure(named: str, done: subprocess.CompletedProcess[str]) -> ReplayError:
    said = " ".join(done.stderr.split())[:_REASON_CHARS]
    return ReplayError(f"`{named}` exited {done.returncode}: {said or 'no reason'}")


def _read[M: BaseModel](
    named: str, done: subprocess.CompletedProcess[str], model: type[M]
) -> M:
    try:
        return model.model_validate(json.loads(done.stdout))
    except (json.JSONDecodeError, ValidationError):
        # The error's own text could hold a case's.
        raise ReplayError(f"`{named}` printed no document that can be read") from None


def _cases(
    amoeba: _Program, machine: str, known: Collection[int]
) -> tuple[HandOffRecord, ...] | None:
    """This machine's new cases that a model was asked about."""
    page = amoeba.activity(*_CASES)
    if page.has_no_cases:
        return None
    # A case has a line for each thing that happened to it.
    numbers = dict.fromkeys(
        line.id
        for line in _all_lines(amoeba, page)
        if line.machine in (machine, None) and line.id not in known
    )
    records = (_case_record(amoeba, number, machine) for number in numbers)
    return tuple(record for record in records if record is not None)


def _all_lines(amoeba: _Program, page: _Activity) -> Iterator[_Line]:
    """The lines of ``page`` and of every older one, newest first."""
    asked: set[str] = set()
    while True:
        yield from page.lines
        if page.next is None:
            return
        if page.next in asked:
            raise ReplayError("the list of cases does not end: it gave a page twice")
        asked.add(page.next)
        page = amoeba.activity(*_CASES, "--before", page.next)


def _case_record(amoeba: _Program, number: int, machine: str) -> HandOffRecord | None:
    """The case as a hand-off; ``None`` for one the hook asked no model about."""
    arguments = ("activity", f"case:{number}", "-j")
    fields = amoeba.document(_ShownCase, *arguments).record.case
    try:
        case = _Case.model_validate(fields)
    except ValidationError:
        raise ReplayError(f"case {number} cannot be read") from None
    if (
        case.machine != machine
        or case.entry_point != CaseEntryPoint.TURN_END
        or case.reason in _UNJUDGED
    ):
        return None
    return HandOffRecord(
        source=Source.CASE,
        session=case.conversation,
        at=case.opened_at,
        cwd=case.directory,
        message=case.message,
        fields=fields,
    )
