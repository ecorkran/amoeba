"""A record of the user's words is never precedent (slice 271, D9), nor is a case that
rests on one (slice 320, D6).

The record here is the one most likely to leak: same project and directory as the
asking run, and its words are about the question asked.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

from store.question_support import NOW

from amoeba.operations.decisions import decisions
from amoeba.operations.pause_models import HandlePauseOutcome
from amoeba.operations.processes import WaitableChild
from amoeba.operations.standing import standing
from amoeba.operations.steps.models_cases import CaseSettleOutcome
from amoeba.store.questions import get_question
from amoeba.store.said import NewSaid, record_said
from amoeba.upstream.squadron.launch import LaunchError, LaunchLogs
from operations.case_steps_support import CaseRig
from operations.handle_rig import KEY, PROJECT_ID, World, world
from operations.status_placed import list_view

MARKER = "quokkaword"
STANDING_TEXT = "Keep modules small."


def _record_the_users_words(w: World) -> None:
    new = NewSaid(
        session_id="s1",
        entry_uuid="e1",
        project_id=PROJECT_ID,
        directory=str(w.directory),
        text=f"The file length limit is {MARKER} lines.",
        text_cut=False,
        question=f"What is the file length limit? {MARKER}",
        question_cut=False,
    )
    with w.store.write() as transaction:
        record_said(transaction, new, now=NOW, expires_at=NOW + timedelta(days=30))


def _decide_a_case_on_the_words(w: World) -> None:
    """A case of the same project, settled, whose basis holds the marker."""
    rig = CaseRig(w.store)
    case, _ = rig.open_judged(
        conversation="s1", here={"project_id": PROJECT_ID}, directory=str(w.directory)
    )
    outcome = rig.settle(case, conversation="s1", said=1, text=f"Keep to {MARKER}.")
    assert outcome is CaseSettleOutcome.SETTLED


def _watch_the_children(w: World) -> list[str]:
    """Everything each child is given: its argv and, for an answering run, every
    file in its scratch directory at the moment it starts."""
    given: list[str] = []
    start = w.deps.spawn

    def watched(
        argv: Sequence[str], cwd: Path, logs: LaunchLogs
    ) -> WaitableChild | LaunchError:
        given.extend(argv)
        if "--resume" not in argv:
            given.extend(
                path.read_text(encoding="utf-8")
                for path in cwd.rglob("*")
                if path.is_file()
            )
        return start(argv, cwd, logs)

    w.deps = replace(w.deps, spawn=watched)
    return given


def test_an_answering_run_and_the_precedent_lists_never_show_a_record(
    tmp_path: Path,
) -> None:
    with world(tmp_path) as w:
        _record_the_users_words(w)
        standing(w.store, {"text": STANDING_TEXT}, max_chars=1000, now=NOW)
        given = _watch_the_children(w)

        result = w.handle()

        assert result.outcome is HandlePauseOutcome.RESUMED, result
        with w.store.read() as transaction:
            question = get_question(transaction, KEY)
        assert question is not None
        decided = decisions(w.store, {}, now=NOW)
        listed = list_view(
            w.store,
            w.config,
            {"subject": "standing"},
            directory=w.directory,
            deps=w.deps,
        )
        # Each place holds something, so the marker's absence says something.
        assert any(STANDING_TEXT in text for text in given)
        assert STANDING_TEXT in listed.model_dump_json()
        assert decided.records
        assert not [text for text in given if MARKER in text]
        assert MARKER not in repr(question)
        assert MARKER not in decided.model_dump_json()
        assert MARKER not in listed.model_dump_json()


def test_an_answering_run_and_the_standing_list_never_show_a_case(
    tmp_path: Path,
) -> None:
    with world(tmp_path) as w:
        _record_the_users_words(w)
        _decide_a_case_on_the_words(w)
        standing(w.store, {"text": STANDING_TEXT}, max_chars=1000, now=NOW)
        given = _watch_the_children(w)

        result = w.handle()

        assert result.outcome is HandlePauseOutcome.RESUMED, result
        with w.store.read() as transaction:
            question = get_question(transaction, KEY)
        listed = list_view(
            w.store,
            w.config,
            {"subject": "standing"},
            directory=w.directory,
            deps=w.deps,
        )
        # The PM is shown the case and what it rests on.
        (case,) = decisions(w.store, {}, now=NOW).cases
        assert MARKER in case.based_on[0].text
        assert any(STANDING_TEXT in text for text in given)
        assert not [text for text in given if MARKER in text]
        assert question is not None
        assert MARKER not in repr(question)
        assert MARKER not in listed.model_dump_json()
