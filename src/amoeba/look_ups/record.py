"""The look-up on Amoeba's own record (slice 322, D2).

It asks as any reader does: ``list sessions`` and ``activity``, once, and without the
step after an operation, which can claim work that waits for this machine.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Final

from amoeba import wiring
from amoeba.client.errors import HubUnreachableError
from amoeba.look_ups.models import (
    Found,
    LookUpRepo,
    LookUpSources,
    NotKnown,
    NotValid,
    StandingText,
    standing_fact,
)
from amoeba.look_ups.programs import require_live
from amoeba.look_ups.words import counted
from amoeba.operations.activity_models import (
    ActivityLineView,
    ActivityOutcome,
    ActivityResult,
)
from amoeba.operations.list_sessions import SessionsView, board_state
from amoeba.operations.list_view import ListSubject
from amoeba.store.vocabulary import ActivityKind
from amoeba.wire.times import TICK_TIMES

#: How many things the user said, and how many releases, are given.
_NEWEST: Final = 20
_FIRST_LINE_CHARS: Final = 200


class RecordPart(StrEnum):
    """What of the record is asked for."""

    SESSIONS = "sessions"
    SAID = "said"
    RELEASES = "releases"
    STANDING = "standing"


def amoeba_record(
    sources: LookUpSources,
    repo: LookUpRepo | None,
    *,
    what: RecordPart,
    number: int | None = None,
) -> Found:
    """The repo's live sessions, what the user said there, its releases, or the
    standing answers that the prompt had no room for."""
    if what is RecordPart.STANDING:
        return _standing(sources.standing, number)
    if number is not None:
        raise NotValid("a number goes with `standing` alone")
    require_live(sources)
    if repo is None:
        raise NotKnown("this session is in no repo that Amoeba knows")
    match what:
        case RecordPart.SESSIONS:
            return _sessions(repo.name)
        case RecordPart.SAID:
            return _said(repo.name)
        case RecordPart.RELEASES:
            return _releases(repo.name)


def _ask(name: wiring.OperationName, document: dict[str, object]) -> object:
    """The operation's result, in one attempt.

    Raises:
        NotKnown: It failed. The reason holds no address and no path.
    """
    try:
        return wiring.invoke(
            name,
            document,
            Path.cwd(),
            wiring.Door.MCP,
            after_step=False,
            door_times=TICK_TIMES,
        )
    except HubUnreachableError as error:
        raise NotKnown("the hub did not answer") from error
    except wiring.OPERATIONAL_ERRORS as error:
        raise NotKnown("Amoeba's record could not be read") from error


def _moment(at: datetime) -> str:
    return f"{at.astimezone(UTC):%Y-%m-%d %H:%M} UTC"


# --- sessions ---------------------------------------------------------------------


def _sessions(member: str) -> Found:
    view = _ask(wiring.OperationName.LIST, {"subject": ListSubject.SESSIONS.value})
    if not isinstance(view, SessionsView):
        raise NotKnown("Amoeba's record could not be read")
    rows = [row for row in view.sessions if row.member_name == member]
    if not rows:
        return Found("No session is running there.", "no session is running there")
    lines: list[str] = []
    for row in rows:
        state = board_state(row.report).value.replace("_", " ")
        lines.append(
            f"{row.session_id[:8]} on {row.machine}, since {_moment(row.started_at)}: "
            f"{state}"
        )
        if row.report is not None:
            said = row.report.line or "(no line)"
            lines.append(f"  reported {_moment(row.report.reported_at)}: {said}")
    return Found("\n".join(lines), f"{counted(len(rows), 'session')} running there")


# --- what is kept of a member -----------------------------------------------------


def _lines(member: str, kind: ActivityKind) -> tuple[list[ActivityLineView], bool]:
    """The newest records of the kind, newest first, and whether there may be older
    ones."""
    document: dict[str, object] = {"member": member, "kind": kind.value}
    answer = _ask(wiring.OperationName.ACTIVITY, document)
    if not isinstance(answer, ActivityResult):
        raise NotKnown("Amoeba's record could not be read")
    if answer.outcome is not ActivityOutcome.LISTED:
        raise NotKnown("Amoeba has no such member")
    # A release that was given its version later has two lines, which say the same.
    records = {line.id: line for line in reversed(answer.lines)}
    newest = sorted(records.values(), key=lambda line: line.at, reverse=True)
    return newest[:_NEWEST], len(newest) > _NEWEST or answer.next is not None


def _said(member: str) -> Found:
    lines, more = _lines(member, ActivityKind.SAID)
    if not lines:
        return _none("what the user said there", more)
    texts = [f"said #{one.id}, {_moment(one.at)}: {one.text}" for one in lines]
    fact = f"the user last wrote there on {_moment(lines[0].at)}"
    return _found(texts, fact, lines, more)


def _releases(member: str) -> Found:
    lines, more = _lines(member, ActivityKind.RELEASE)
    if not lines:
        return _none("a release that was reported", more)
    texts = [
        f"{one.detail or 'no version yet'}, {_moment(one.at)}: {one.text}"
        for one in lines
    ]
    newest = lines[0]
    fact = f"the newest reported is {newest.detail or 'of no version yet'}"
    return _found(texts, f"{fact}, {_moment(newest.at)}", lines, more)


def _none(what: str, more: bool) -> Found:
    if more:
        raise NotKnown(f"the newest records hold nothing of {what}; older ones may")
    return Found(f"Amoeba's record has nothing of {what}.", "its record has none")


def _found(
    texts: list[str], fact: str, lines: list[ActivityLineView], more: bool
) -> Found:
    if more:
        texts.append("There may be older ones, which are not listed.")
    return Found("\n".join(texts), fact, cut=any(line.text_cut for line in lines))


# --- standing answers -------------------------------------------------------------


def _standing(answers: tuple[StandingText, ...], number: int | None) -> Found:
    """Those the prompt had no room for: their numbers and first lines, or one whole."""
    if number is None:
        if not answers:
            text = "Every standing answer that applies is in the prompt."
            return Found(text, "none was left out of the prompt")
        texts = [f"#{one.number}: {_first_line(one.text)}" for one in answers]
        fact = f"{counted(len(answers), 'standing answer')} left out of the prompt"
        return Found("\n".join(texts), fact)
    for one in answers:
        if one.number == number and one.cut:
            text = f"{one.text}\n(The rest of it is not given.)"
            fact = f"the beginning of standing answer #{number}"
            return Found(text, fact, cut=True)
        if one.number == number:
            return Found(one.text, standing_fact(number))
    text = f"No standing answer #{number} was left out of the prompt."
    return Found(text, "it is not among those left out of the prompt")


def _first_line(text: str) -> str:
    line = next((line.strip() for line in text.splitlines() if line.strip()), "")
    if len(line) <= _FIRST_LINE_CHARS:
        return line
    return line[: _FIRST_LINE_CHARS - 1] + "…"
