"""Whether the prompts are still those a run began with (slice 321, D7, Stopping)."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Final

from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_judge import prompt_of
from amoeba.store.vocabulary import SaidSource
from replay.grade import grade_prompt
from replay.records import (
    Entry,
    EntryState,
    HandOffRecord,
    LabelReply,
    RepoThen,
    RestsOn,
    Source,
)

_AT: Final = datetime(2026, 1, 1, tzinfo=UTC)
_SAID: Final = SaidRecordView(
    id=1,
    source=SaidSource.SESSION,
    session_id="session",
    entry_uuid="entry",
    machine="machine",
    project_id=None,
    directory="/repo",
    text="Build it.",
    text_cut=False,
    question="What next?",
    question_cut=False,
    written_at=_AT,
    expires_at=_AT,
)
#: One invented hand-off with something in every part of a prompt.
_FIXED: Final = Entry(
    id="fixed",
    record=HandOffRecord(
        source=Source.LOG,
        session="session",
        at=_AT,
        cwd="/repo",
        message="Shall I go on?",
        fields={},
    ),
    state=EntryState.TO_LABEL,
    known=JudgeInput(
        cwd="/repo",
        message="Shall I go on?",
        requests=("Build it.",),
        said_numbers=(1,),
        answered="What next?",
        dialogs="A dialog answer.",
        said_shown=(_SAID,),
        standing=(StandingAnswer(1, "all", "2026-01-01", "Commit freely."),),
        rules="A rule.",
        memory="A memory.",
        decided=("An earlier decision.",),
    ),
    said=(_SAID,),
    replies=(),
    repo=RepoThen(
        checkout="/repo",
        git_directory="/repo/.git",
        commit="0" * 40,
        refs={},
        main_ref="refs/heads/main",
        recent_commits=(),
        unknown=(),
    ),
    main_rules="Main's rule.",
)
_FIXED_LABEL: Final = LabelReply(
    reply_settles=True,
    settled=True,
    rests_on=RestsOn.MESSAGE,
    decision="Go on.",
    actions=(),
)


def prompts_hash() -> str:
    """A SHA-256 over the judge's and the grader's prompts as the code makes them now
    for one fixed, invented input. It changes with the instructions, the guarded list
    and the code that builds a prompt."""
    if _FIXED.known is None:
        raise AssertionError("the fixed input has what was known")
    judge = prompt_of(_FIXED.known)
    grader = grade_prompt(_FIXED, _FIXED_LABEL, "Go on with it.")
    return hashlib.sha256(f"{judge}\0{grader}".encode()).hexdigest()
