"""Whether the prompts are still those a run began with (slice 321, D7, Stopping)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from datetime import UTC, datetime
from typing import Final

from amoeba.look_ups.models import LookUpRepo, LookUpSources
from amoeba.look_ups.server import INSTRUCTIONS
from amoeba.look_ups.table import LOOK_UP_TOOLS, tool_schema
from amoeba.operations.check_input import MainRules, RuleFile
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_check import check_prompt
from amoeba.operations.stand_in_judge import prompt_of, standing_given
from amoeba.operations.stand_in_prompt import ShownRepo
from amoeba.operations.stand_in_rewrite import rewrite_prompt
from amoeba.store.vocabulary import SaidSource
from replay.check_then import shown_then
from replay.grade import grade_prompt
from replay.invented_mandate import INVENTED_MANDATE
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
        repos=(ShownRepo("repo", "/repo"),),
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
_FIXED_RULES: Final = MainRules(
    (RuleFile("CLAUDE.md", "Main's rule.", "Main's rule."),), "main", "0" * 40
)


def _look_ups_told() -> str:
    """What the judge is told of its look-ups beside its prompt."""
    repo = LookUpRepo(name="repo", project_id=None, path="/repo", place="/repo")
    sources = LookUpSources(repos=(repo,), pypi="", npm="")
    tools = {
        name.value: [tool.description, tool_schema(tool, sources)]
        for name, tool in LOOK_UP_TOOLS.items()
    }
    return json.dumps([INSTRUCTIONS, tools])


def prompts_hash(*, mandate: bool = False) -> str:
    """A SHA-256 over the prompts of the judge, the check, the rewrite and the grader as
    the code makes them now for one fixed, invented input, and what the judge is told of
    its look-ups. With ``mandate`` the judge and the check are shown the invented one.
    It changes with the instructions, the guarded list and the code that builds a
    prompt."""
    if _FIXED.known is None:
        raise AssertionError("the fixed input has what was known")
    shown = INVENTED_MANDATE if mandate else None
    known = _FIXED.known.model_copy(update={"mandate": shown})
    told = (
        prompt_of(known),
        grade_prompt(_FIXED, _FIXED_LABEL, "Go on with it."),
        _look_ups_told(),
        check_prompt(
            replace(shown_then(_FIXED, _FIXED_RULES), mandate=shown),
            "Go on with it.",
            standing_given(known.standing, ()),
            (),
        ),
        rewrite_prompt(known, "Go on with it.", "It does not say with what."),
    )
    return hashlib.sha256("\0".join(told).encode()).hexdigest()
