"""``list``'s default view and ``--all`` (slice 229, D3; slice 269, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.decision_support import CORE, LINT, TOOLS, TRADING, seed_programs
from store.question_support import NOW, claimed_question
from store.seed import insert_program
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.deps import Deps
from amoeba.operations.list_registry import MachinesView, ProgramsView
from amoeba.operations.list_view import (
    SUBJECT_ALIASES,
    DefaultListView,
    ListOutcome,
    ListRequest,
    ListSubject,
)
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.status_models import HereKind, StatusOutcome, StatusResult
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.answers import add_pm_answer, record_resume
from amoeba.store.models import QuestionKey
from amoeba.store.notes import NewNote, insert_note
from amoeba.store.question_closing import close_question
from amoeba.store.questions import get_question, insert_question
from amoeba.store.store import Store
from amoeba.store.vocabulary import ClosedReason, ResumeOutcome
from amoeba.wire.times import DOOR_VERSION
from operations.list_support import ListCf, project_entry
from operations.status_placed import list_view
from operations.status_support import CfAnswer, status_deps

ELSEWHERE = Path("/work/elsewhere")
#: ``CORE``'s checkout, as ``seed_programs`` records it.
CORE_CHECKOUT = Path(f"/work/{CORE}")
#: A program with no members.
HOLLOW = "hollow"
PROJECTS = [project_entry(CORE, "core", "/work/core"), project_entry(LINT, "lint")]
CONFIG = user_config()
RECENT = QuestionKey("run-recent", "2026-11-09T10:00:00+00:00")
OLD = QuestionKey("run-old", "2026-09-01T10:00:00+00:00")
ANSWERED = QuestionKey("run-answered", "2026-11-09T11:00:00+00:00")


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_programs(opened)
        yield opened


def _deps(tmp_path: Path) -> Deps:
    cf = ListCf(PROJECTS, {ELSEWHERE: CfAnswer.NOT_A_PROJECT, CORE_CHECKOUT: CORE})
    return status_deps(tmp_path, cf=cf, runs=[])


def _list(
    store: Store,
    tmp_path: Path,
    document: dict[str, object] | None = None,
    directory: Path = ELSEWHERE,
) -> ListOutcome:
    return list_view(
        store, CONFIG, document or {}, directory=directory, deps=_deps(tmp_path)
    )


def _default(
    store: Store,
    tmp_path: Path,
    document: dict[str, object] | None = None,
    directory: Path = ELSEWHERE,
) -> DefaultListView:
    result = _list(store, tmp_path, document, directory)
    assert isinstance(result, DefaultListView)
    return result


def _answer_one(store: Store) -> None:
    """``LINT``'s question, answered by the PM and delivered now."""
    with store.write() as transaction:
        insert_question(
            transaction, claimed_question(ANSWERED, member_id=LINT), now=NOW
        )
        seq = add_pm_answer(transaction, ANSWERED, "yes", now=NOW, via=None)
        record_resume(
            transaction,
            seq,
            ResumeOutcome.RESUMED,
            detail=None,
            log=None,
            at=NOW,
            claim_id=None,
        )


def _add_hollow_program(store: Store) -> None:
    with store.write() as transaction:
        insert_program(
            transaction,
            program_id=HOLLOW,
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )


def _settle_two(store: Store) -> None:
    """One question closed 2 days ago, one closed 60 days ago (window is 30)."""
    with store.write() as transaction:
        for key, member, age in ((RECENT, CORE, 2), (OLD, LINT, 60)):
            insert_question(
                transaction,
                claimed_question(key, member_id=member),
                now=NOW - timedelta(days=age + 1),
            )
            current = get_question(transaction, key)
            assert current is not None
            assert close_question(
                transaction,
                key,
                ClosedReason.DISMISSED,
                "not needed",
                current.state,
                current.updated_at,
                NOW - timedelta(days=age),
            )


def test_a_member_checkout_lists_every_member_its_own_program_first(
    store: Store, tmp_path: Path
) -> None:
    view = _default(store, tmp_path, directory=CORE_CHECKOUT)

    assert view.outcome is StatusOutcome.LISTED
    assert view.here.kind is HereKind.MEMBER
    assert (view.here.member, view.here.programs) == ("core-name", (TRADING,))
    assert view.here_id == CORE
    # ``tools`` sorts before ``trading``, so the order is the caller's doing.
    assert view.programs == (TRADING, TOOLS)
    assert [row.project_id for row in view.members] == [CORE, LINT]
    assert view.settled is None


def test_a_non_project_directory_lists_every_program_empty_ones_included(
    store: Store, tmp_path: Path
) -> None:
    _add_hollow_program(store)

    view = _default(store, tmp_path)

    assert sorted(view.programs) == sorted([TRADING, TOOLS, HOLLOW])
    assert sorted(row.project_id for row in view.members) == sorted([CORE, LINT])


def test_a_program_filter_narrows_the_programs_and_members(
    store: Store, tmp_path: Path
) -> None:
    view = _default(store, tmp_path, {"program": TOOLS}, CORE_CHECKOUT)

    assert view.programs == (TOOLS,)
    assert [row.project_id for row in view.members] == [LINT]


def test_an_unknown_program_rejects_the_default_view(
    store: Store, tmp_path: Path
) -> None:
    result = _list(store, tmp_path, {"program": "nope"})

    assert isinstance(result, StatusResult)
    assert result.outcome is StatusOutcome.REJECTED
    assert result.rejection is RejectCode.UNKNOWN_PROGRAM


@pytest.mark.parametrize("show_all", [False, True])
def test_the_document_has_settled_only_with_all_and_keeps_a_null_here(
    store: Store, tmp_path: Path, show_all: bool
) -> None:
    document = _default(store, tmp_path, {"all": show_all}).document()

    added = {"settled"} if show_all else set[str]()
    assert (
        set(document) == {"here", "here_id", "members", "outcome", "programs"} | added
    )
    assert document["here"] == {
        "kind": "not_a_project",
        "member": None,
        "programs": [],
    }


def test_all_adds_settled_and_nothing_else(store: Store, tmp_path: Path) -> None:
    _settle_two(store)
    plain = _default(store, tmp_path)
    everything = _default(store, tmp_path, {"all": True})

    document = everything.document()
    assert {k: v for k, v in document.items() if k != "settled"} == plain.document()


def test_settled_in_a_member_checkout_holds_every_programs_questions(
    store: Store, tmp_path: Path
) -> None:
    _settle_two(store)
    _answer_one(store)

    everywhere = _default(store, tmp_path, {"all": True}, CORE_CHECKOUT)
    narrowed = _default(store, tmp_path, {"all": True, "program": TOOLS}, CORE_CHECKOUT)

    assert everywhere.settled is not None
    assert {entry.programs for entry in everywhere.settled} == {(TRADING,), (TOOLS,)}
    assert narrowed.settled is not None
    assert [entry.programs for entry in narrowed.settled] == [(TOOLS,)]


def test_settled_holds_what_ended_inside_the_window_with_names(
    store: Store, tmp_path: Path
) -> None:
    _settle_two(store)
    _answer_one(store)

    result = _default(store, tmp_path, {"all": True})

    assert result.settled is not None
    assert [(e.run_id, e.ended) for e in result.settled] == [
        (ANSWERED.run_id, AnsweredBy.PM),
        (RECENT.run_id, ClosedReason.DISMISSED),
    ]
    assert [e.member_name for e in result.settled] == ["lint-name", "core-name"]
    assert [e.programs for e in result.settled] == [(TOOLS,), (TRADING,)]


def test_a_settled_item_older_than_the_window_is_absent(
    store: Store, tmp_path: Path
) -> None:
    _settle_two(store)

    result = _default(store, tmp_path, {"all": True})

    assert result.settled is not None
    assert OLD.run_id not in [e.run_id for e in result.settled]


def test_settled_follows_the_program_filter(store: Store, tmp_path: Path) -> None:
    _settle_two(store)

    result = _default(store, tmp_path, {"all": True, "program": TOOLS})

    assert result.settled == ()


def test_settled_with_nothing_settled_is_empty_not_null(
    store: Store, tmp_path: Path
) -> None:
    result = _default(store, tmp_path, {"all": True})

    assert result.settled == ()


@pytest.mark.parametrize(
    "subject", ["members", "dependencies", "member", "dependency", "rules", "rule"]
)
def test_all_with_members_or_dependencies_is_rejected(
    store: Store, tmp_path: Path, subject: str
) -> None:
    result = _list(store, tmp_path, {"subject": subject, "all": True})

    assert isinstance(result, StatusResult)
    assert result.outcome is StatusOutcome.REJECTED
    assert result.rejection is RejectCode.MALFORMED
    assert "all does not apply" in result.problems[0]


def test_all_with_programs_is_accepted(store: Store, tmp_path: Path) -> None:
    result = _list(store, tmp_path, {"subject": "programs", "all": True})

    assert isinstance(result, ProgramsView)


def test_an_unknown_program_is_rejected_listing_the_known_ones(
    store: Store, tmp_path: Path
) -> None:
    result = _list(store, tmp_path, {"subject": "members", "program": "typo"})

    assert isinstance(result, StatusResult)
    assert result.rejection is RejectCode.UNKNOWN_PROGRAM
    assert TRADING in result.problems[0]


def test_a_bad_subject_is_malformed(store: Store, tmp_path: Path) -> None:
    result = _list(store, tmp_path, {"subject": "everything"})

    assert isinstance(result, StatusResult)
    assert result.rejection is RejectCode.MALFORMED


def test_each_singular_form_names_the_same_subject_as_its_plural() -> None:
    assert SUBJECT_ALIASES == {
        "program": ListSubject.PROGRAMS,
        "member": ListSubject.MEMBERS,
        "dependency": ListSubject.DEPENDENCIES,
        "machine": ListSubject.MACHINES,
        "session": ListSubject.SESSIONS,
        "rule": ListSubject.RULES,
        "mandate": ListSubject.MANDATES,
    }
    for singular, subject in SUBJECT_ALIASES.items():
        assert ListRequest.model_validate({"subject": singular}).subject is subject
        assert ListRequest.model_validate({"subject": subject.value}).subject is subject


def test_the_default_view_sweeps_nothing(store: Store, tmp_path: Path) -> None:
    deps = _deps(tmp_path)
    aged = deps.clock() - timedelta(days=CONFIG.prune_after_days + 1)
    note = NewNote("aged-note", CORE, LINT, None, "subject", "body")
    with store.write() as transaction:
        insert_note(transaction, note, [LINT], aged)

    _list(store, tmp_path)

    with store.read() as transaction:
        row = transaction.execute("SELECT count(*) FROM messages").fetchone()
        assert row is not None and row[0] == 1


def test_machines_lists_the_calling_machine_and_marks_it(
    store: Store, tmp_path: Path
) -> None:
    result = _list(store, tmp_path, {"subject": "machines"})

    assert isinstance(result, MachinesView)
    assert result.hub_door_version == DOOR_VERSION
    assert [(row.name, row.calling) for row in result.machines] == [("local", True)]


@pytest.mark.parametrize("extra", [{"all": True}, {"program": TRADING}])
def test_machines_takes_neither_all_nor_a_program(
    store: Store, tmp_path: Path, extra: dict[str, object]
) -> None:
    result = _list(store, tmp_path, {"subject": "machines", **extra})

    assert isinstance(result, StatusResult)
    assert result.rejection is RejectCode.MALFORMED
