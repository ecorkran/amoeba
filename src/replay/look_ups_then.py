"""What the judge may look at of a past hand-off (slice 322, D9): its repo as it stood
then, and the look-ups that its own case holds. Everything else is unknown."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict, JsonValue, ValidationError

from amoeba.cli.stand_in_look_ups import sources_for
from amoeba.look_ups.models import (
    FACT_MAX_CHARS,
    KEPT_ANSWER_MAX_CHARS,
    LookUp,
    LookUpRepo,
    LookUpSources,
)
from amoeba.operations.case_models import LookUpView
from replay.files import SetFiles
from replay.past_repo import open_past_repo
from replay.records import Entry, HandOffRecord

#: Unknown of every past repo, beside what its ``unknown`` says.
_BRANCH_UNKNOWN: Final = "Which branch was checked out then is not known."


@contextmanager
def open_sources(files: SetFiles, entry: Entry) -> Generator[LookUpSources]:
    """What the judge of ``entry`` may look at. Its past repo, when it has one, is there
    until the block ends.

    Raises:
        CommitGone, GitFailed: The past repo cannot be made.
    """
    if entry.repo is None or not _was_a_members(entry):
        yield _sources(entry, None)
        return
    with open_past_repo(files, entry.repo) as place:
        yield _sources(entry, place)


def _was_a_members(entry: Entry) -> bool:
    """Whether the hand-off's directory was a member's, as the records of what the user
    said there have it. The hook gives any other no repo."""
    return any(record.project_id is not None for record in entry.said or ())


def _sources(entry: Entry, place: Path | None) -> LookUpSources:
    if entry.known is None:
        raise AssertionError("an entry that is judged has what was known")
    repos: tuple[LookUpRepo, ...] = ()
    not_known: tuple[str, ...] = ()
    if entry.repo is not None and place is not None:
        checkout = Path(entry.repo.checkout)
        repos = (
            LookUpRepo(
                name=_Named.member_in(entry.record) or checkout.name,
                project_id=None,  # nothing that needs it can be asked of the past
                path=str(checkout),
                place=str(place),
            ),
        )
        not_known = (*entry.repo.unknown, _BRANCH_UNKNOWN)
    return sources_for(repos, entry.known.standing).model_copy(
        update={
            "live": False,
            "not_known": not_known,
            "recorded": _recorded(entry.record),
        }
    )


class _Member(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str


class _Named(BaseModel):
    """The member that a case names; a log line names none."""

    model_config = ConfigDict(extra="ignore")

    member: _Member | None = None

    @classmethod
    def member_in(cls, record: HandOffRecord) -> str | None:
        member = cls.model_validate(record.fields).member
        return None if member is None else member.name


def _recorded(record: HandOffRecord) -> tuple[LookUp, ...]:
    """The look-ups that the hand-off's own case holds; none from before slice 322."""
    held = record.fields.get("look_ups")
    given = [_look_up(one) for one in held] if isinstance(held, list) else []
    return tuple(look_up for look_up in given if look_up is not None)


def _look_up(held: JsonValue) -> LookUp | None:
    """One of a case's look-ups; ``None`` for one of another release that this one does
    not know, which then is unknown as any other."""
    try:
        view = LookUpView.model_validate(held)
        return LookUp.model_validate(
            {
                **view.model_dump(),
                # A shown case writes control characters out, which makes it longer.
                "fact": view.fact[:FACT_MAX_CHARS],
                "answer": view.answer[:KEPT_ANSWER_MAX_CHARS],
                "cut": view.cut or len(view.answer) > KEPT_ANSWER_MAX_CHARS,
            }
        )
    except ValidationError:
        return None  # as the docstring says
