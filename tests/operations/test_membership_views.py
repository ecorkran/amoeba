"""The results that name a member's programs, for a member in two (slice 267, D7):
``status``, ``list`` and ``decisions``."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.decision_support import (
    CORE,
    FIRST,
    LINT,
    TOOLS,
    TRADING,
    seed_programs,
    waiting_then_pm,
)
from store.question_support import NOW, waiting_question
from store.seed import insert_membership, insert_pair
from store_open import open_local_store
from user_configs import user_config

from amoeba.operations.decisions import decisions
from amoeba.operations.deps import Deps
from amoeba.operations.list_registry import DependenciesView, MembersView, ProgramsView
from amoeba.operations.list_view import DefaultListView
from amoeba.operations.status_models import MemberStatus, StatusResult
from amoeba.store.models import Session
from amoeba.store.programs import remove_member
from amoeba.store.questions import insert_question
from amoeba.store.sessions import upsert_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import ConsumedMode
from amoeba.upstream.squadron.run_list import ListedCheckpoint, ListedRun
from amoeba.wire.times import DOOR_VERSION
from operations.list_support import ListCf, project_entry
from operations.status_placed import list_view, status
from operations.status_support import status_deps

CONFIG = user_config()
#: ``CORE`` is in both programs; ``LINT`` in ``tools`` only.
BOTH = (TOOLS, TRADING)
RUNNING = "run-running"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        seed_programs(opened)
        with opened.write() as transaction:
            insert_membership(
                transaction, member_id=CORE, program_id=TOOLS, added_at=NOW
            )
            insert_pair(
                transaction,
                program_id=TOOLS,
                provider_id=LINT,
                consumer_id=CORE,
                consumed=ConsumedMode.FROM_SOURCE,
                registered_at=NOW,
                updated_at=NOW,
            )
        yield opened


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """``CORE``'s checkout, which the stub ``cf`` knows by ``CORE``."""
    directory = tmp_path / "core"
    directory.mkdir()
    return directory


def _deps(tmp_path: Path, checkout: Path, runs: list[ListedRun]) -> Deps:
    projects = [project_entry(CORE, "core"), project_entry(LINT, "lint")]
    return status_deps(tmp_path, cf=ListCf(projects, {checkout: CORE}), runs=runs)


def _runs(checkout: Path) -> list[ListedRun]:
    """A running run of ``CORE``'s, and the paused run its question waits on."""
    checkpoint = ListedCheckpoint("agent_question", FIRST.paused_at, "Which?")
    return [
        ListedRun(RUNNING, "asks_question", "running", checkout, None),
        ListedRun(FIRST.run_id, "asks_question", "paused", checkout, checkpoint),
    ]


def _status(
    store: Store,
    tmp_path: Path,
    checkout: Path,
    runs: list[ListedRun],
    document: object = None,
) -> StatusResult:
    deps = _deps(tmp_path, checkout, runs)
    return status(
        store,
        CONFIG,
        {} if document is None else document,
        directory=checkout,
        deps=deps,
    )


def _wait_on_a_question(store: Store) -> None:
    with store.write() as transaction:
        insert_question(transaction, waiting_question(FIRST, member_id=CORE), now=NOW)


def _start_session(store: Store, deps: Deps) -> None:
    now = deps.clock()
    session = Session(
        session_id="session-core",
        member_id=CORE,
        client="claude-code",
        directory="/work/core",
        started_at=now,
        heartbeat_at=now,
        push_confirmed_at=None,
        client_version="0.2.3",
        door_version=DOOR_VERSION,
    )
    with store.write() as transaction:
        upsert_session(transaction, session)


def _shown(result: StatusResult) -> dict[str, MemberStatus]:
    """``CORE``'s entry under each program that lists it."""
    return {
        program.program: member
        for program in result.programs
        for member in program.members
        if member.member.id == CORE
    }


def test_status_lists_a_shared_member_under_each_program_with_the_same_entries(
    store: Store, tmp_path: Path, checkout: Path
) -> None:
    _wait_on_a_question(store)
    _start_session(store, _deps(tmp_path, checkout, []))

    result = _status(store, tmp_path, checkout, _runs(checkout))

    assert result.here is not None
    assert result.here.programs == BOTH
    shown = _shown(result)
    assert tuple(shown) == BOTH
    assert shown[TOOLS] == shown[TRADING]
    assert {run.run_id for run in shown[TOOLS].runs} == {RUNNING, FIRST.run_id}
    assert [item.run_id for item in shown[TOOLS].waiting_on_pm] == [FIRST.run_id]
    assert [item.directory for item in shown[TOOLS].sessions] == ["/work/core"]


def test_status_program_narrows_to_one_and_here_still_names_both(
    store: Store, tmp_path: Path, checkout: Path
) -> None:
    result = _status(store, tmp_path, checkout, [], {"program": TRADING})

    assert [program.program for program in result.programs] == [TRADING]
    assert result.here is not None
    assert result.here.programs == BOTH


def test_a_closed_question_is_one_entry_with_every_program(
    store: Store, tmp_path: Path, checkout: Path
) -> None:
    _wait_on_a_question(store)

    result = _status(store, tmp_path, checkout, [])

    assert [(entry.run_id, entry.programs) for entry in result.closed_now] == [
        (FIRST.run_id, BOTH)
    ]


@pytest.mark.parametrize("program", [None, TOOLS, TRADING])
def test_list_members_has_a_shared_member_once_with_all_its_programs(
    store: Store, tmp_path: Path, checkout: Path, program: str | None
) -> None:
    document = {"subject": "members"} | (
        {} if program is None else {"program": program}
    )

    view = list_view(
        store,
        CONFIG,
        document,
        directory=checkout,
        deps=_deps(tmp_path, checkout, []),
    )

    assert isinstance(view, MembersView)
    rows = {row.project_id: row for row in view.members}
    assert [row.project_id for row in view.members] == (
        [CORE] if program == TRADING else [CORE, LINT]
    )
    assert rows[CORE].programs == BOTH
    assert [(ref.provider, ref.program) for ref in rows[CORE].depends_on] == [
        (LINT, TOOLS)
    ]


def test_list_programs_and_dependencies_name_the_program_of_each_row(
    store: Store, tmp_path: Path, checkout: Path
) -> None:
    deps = _deps(tmp_path, checkout, [])

    programs = list_view(
        store, CONFIG, {"subject": "programs"}, directory=checkout, deps=deps
    )
    pairs = list_view(
        store, CONFIG, {"subject": "dependencies"}, directory=checkout, deps=deps
    )

    assert isinstance(programs, ProgramsView)
    assert [(row.program, row.members) for row in programs.programs] == [
        (TOOLS, (CORE, LINT)),
        (TRADING, (CORE,)),
    ]
    assert isinstance(pairs, DependenciesView)
    assert [(row.consumer_id, row.program) for row in pairs.dependencies] == [
        (CORE, TOOLS)
    ]


def test_bare_list_from_a_shared_checkout_has_the_members_of_both_each_once(
    store: Store, tmp_path: Path, checkout: Path
) -> None:
    view = list_view(
        store, CONFIG, {}, directory=checkout, deps=_deps(tmp_path, checkout, [])
    )

    assert isinstance(view, DefaultListView)
    assert view.programs == BOTH
    assert view.here.programs == BOTH
    assert [row.project_id for row in view.members] == [CORE, LINT]


@pytest.mark.parametrize("removed", [False, True])
@pytest.mark.parametrize("program", [TOOLS, TRADING])
def test_decisions_of_either_program_list_the_answer_with_both(
    store: Store, program: str, removed: bool
) -> None:
    waiting_then_pm(store, FIRST, CORE, 1)
    if removed:
        with store.write() as transaction:
            remove_member(transaction, CORE, NOW)

    result = decisions(store, {"program": program}, now=NOW)

    assert [record.programs for record in result.records] == [BOTH]
