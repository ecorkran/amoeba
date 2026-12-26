"""``status`` shows ``needs_you``'s entries for its scope (slice 383, D3)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.question_support import MEMBER_ID
from store.seed import insert_program

from amoeba.cli.render.needs_you import NOTHING_NEEDS_YOU
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.runs_document import (
    LookupKind,
    OpenRun,
    RunLookup,
    RunsDocument,
)
from amoeba.operations.status import status
from amoeba.operations.status_models import HereKind, StatusResult
from amoeba.store.memberships import leave_program
from amoeba.store.vocabulary import SessionState
from amoeba.wire.times import DOOR_VERSION
from operations.needs_you_rig import (
    CF_ID,
    answer_it,
    has_checkout,
    machine_in,
    paused_run,
    reports,
    result_in,
    session_says,
    wait_on_pm,
)
from operations.work_support import CONFIG, Rig, key_n, open_rig

#: The program both of the rig's members are in, and one with no members.
PROGRAM = "demo"
OTHER_PROGRAM = "other"
OUTSIDE = HereNotAProject(not_a_project="no project here")
IN_MEMBER_A = HereCaller(project_id=CF_ID)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        with opened.store.write() as transaction:
            insert_program(
                transaction,
                program_id=OTHER_PROGRAM,
                concept_member=None,
                concept_path=None,
                registered_at=opened.now,
                updated_at=opened.now,
            )
        has_checkout(opened, opened.local)
        has_checkout(opened, opened.beta)
        yield opened


def _status(
    rig: Rig,
    *runs: OpenRun,
    program: str | None = None,
    here: HereCaller | HereNotAProject = OUTSIDE,
) -> StatusResult:
    return status(
        rig.store,
        CONFIG,
        {} if program is None else {"program": program},
        here=here,
        runs=RunsDocument(open_runs=runs),
        clock=lambda: rig.now,
        door_version=DOOR_VERSION,
    )


def _unplaced_run() -> OpenRun:
    return paused_run(
        "run-lost", directory=None, lookup=RunLookup(kind=LookupKind.NO_DIRECTORY)
    )


def _run_ids(result: StatusResult) -> list[str]:
    return [entry.run.run_id for entry in result.needs_you if entry.run is not None]


def test_from_outside_any_member_it_shows_what_needs_you_lists(rig: Rig) -> None:
    session_says(rig, "a" * 32, SessionState.WAITING, "Merge now?")
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    reports(rig, rig.beta, paused_run("run-9"))

    shown = _status(rig, paused_run("run-here"), _unplaced_run())

    assert [entry.kind for entry in shown.needs_you] == [
        NeedsYouKind.QUESTION,
        NeedsYouKind.SESSION,
        *[NeedsYouKind.PAUSED_RUN] * 3,
    ]
    assert shown.needs_you == result_in(rig).entries
    assert shown.needs_you_elsewhere == 0
    assert shown.notice == QUOTED_DATA_NOTICE


def test_a_member_of_no_program_is_shown_from_outside_any_member(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    with rig.store.write() as transaction:
        assert leave_program(transaction, MEMBER_ID, PROGRAM)

    shown = _status(rig)

    assert _run_ids(shown) == [key_n(1).run_id]


def test_the_runs_paused_here_now_are_among_the_entries(rig: Rig) -> None:
    """``status`` stores this machine's runs before it reads the entries."""
    reports(rig, rig.local, paused_run("run-before"))

    assert _run_ids(_status(rig, paused_run("run-now"))) == ["run-now"]


def test_another_programs_entries_are_counted_and_not_shown(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    wait_on_pm(rig, key_n(2), machine=rig.beta, member_id="member-b")

    shown = _status(rig, program=OTHER_PROGRAM)
    text = render_waiting(shown, now=rig.now, home=Path("/home/pm"))

    assert (shown.needs_you, shown.needs_you_elsewhere) == ((), 2)
    assert shown.notice is None
    needs = f"{NOTHING_NEEDS_YOU}\n  2 more in other programs: amoeba needs-you\n"
    assert f"\n\n{needs}\n" in text


def test_an_entry_with_no_member_is_shown_in_every_scope(rig: Rig) -> None:
    shown = _status(rig, _unplaced_run(), program=OTHER_PROGRAM)

    assert _run_ids(shown) == ["run-lost"]
    assert shown.needs_you_elsewhere == 0


def test_from_a_members_checkout_it_shows_its_programs(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)

    shown = _status(rig, here=IN_MEMBER_A)

    assert shown.here is not None
    assert (shown.here.kind, shown.here.programs) == (HereKind.MEMBER, (PROGRAM,))
    assert _run_ids(shown) == [key_n(1).run_id]


def test_each_machine_has_its_waiting_work_in_every_scope(rig: Rig) -> None:
    wait_on_pm(rig, key_n(1), machine=rig.beta)
    answer_it(rig, key_n(1))

    shown = _status(rig, program=OTHER_PROGRAM)

    work = {machine.name: machine.waiting_work for machine in shown.machines}
    assert work == {"beta": machine_in(rig, "beta").waiting_work, "local": ()}
    assert [item.run_id for item in work["beta"]] == [key_n(1).run_id]
