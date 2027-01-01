"""What "Needs you" lists of a mandate (slice 325, D7): each hold, what a mandate waits
for, and the run that a hold is about."""

from __future__ import annotations

import shlex
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.question_support import waiting_question
from store.seed import insert_checkout

from amoeba.cli.render.needs_you import render_needs_you
from amoeba.operations.mandate_outcomes import Rest
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouMandate,
    NeedsYouPart,
    Stalls,
)
from amoeba.operations.runs_document import OpenRun, RunsDocument
from amoeba.store.case_values import CaseReason
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.mandate_values import HoldReason, StepPhase
from amoeba.store.models import QuestionKey
from amoeba.store.questions import insert_question
from amoeba.store.store import Store
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind
from operations.case_steps_support import CONVERSATION, OPEN_DAYS
from operations.mandate_holds import HOLDS, hold_it
from operations.mandate_looks import GO_ON, paused
from operations.mandate_rig import MandateRig
from operations.mandate_walks import age_a_mandate
from operations.message_support import RECIPIENT, open_message_store
from operations.needs_you_rig import (
    CF_ID,
    DIRECTORY,
    PAUSED_AT,
    entries_in,
    paused_run,
    result_in,
)

LATER = timedelta(minutes=5)
#: Where each hold is listed: only the user can start a session again.
PARTS = dict.fromkeys(HoldReason, NeedsYouPart.DECIDE) | {
    HoldReason.SESSION_ENDED: NeedsYouPart.BY_HAND
}
START_AGAIN = f"claude --resume {CONVERSATION} 'Carry on with initiative 100.'"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _case_entry(rig: MandateRig, case: int) -> NeedsYouEntry:
    (found,) = [
        entry
        for entry in entries_in(rig)
        if entry.case is not None and entry.case.case == case
    ]
    return found


def _machine_reports(rig: MandateRig, *runs: OpenRun) -> None:
    """The machine's report of its open runs, in the checkout of the rig's member."""
    with rig.store.write() as transaction:
        insert_checkout(
            transaction,
            member_id=RECIPIENT,
            cf_project_id=CF_ID,
            path=DIRECTORY,
            now=rig.now,
        )
        document = RunsDocument(open_runs=runs).model_dump_json()
        put_machine_runs(transaction, document, rig.now)


def _paused_entries(rig: MandateRig) -> list[str]:
    return [
        entry.run.run_id
        for entry in entries_in(rig)
        if entry.kind is NeedsYouKind.PAUSED_RUN and entry.run is not None
    ]


# --- a hold ------------------------------------------------------------------------


@pytest.mark.parametrize("reason", list(HoldReason))
def test_each_hold_is_an_entry_that_stalls_its_mandate(
    rig: MandateRig, reason: HoldReason
) -> None:
    rig.given()
    number = hold_it(rig, reason)
    rig.beat()

    (entry,) = entries_in(rig)

    assert (entry.kind, entry.part, entry.stalls) == (
        NeedsYouKind.CASE,
        PARTS[reason],
        Stalls.MANDATE,
    )
    assert entry.case is not None and entry.text
    assert (entry.case.case, entry.case.reason) == (number, CaseReason.MANDATE_HELD)
    assert entry.case.mandate == NeedsYouMandate(
        mandate=1, initiative=100, step=None, steps_left=6
    )
    if reason is HoldReason.SESSION_ENDED:
        terms = rig.mandate().terms
        there = f"cd {shlex.quote(terms.directory)}"
        assert entry.commands == (f"{there} && {START_AGAIN}", "amoeba carry-stop 1")
        assert entry.run_on == terms.machine
    else:
        assert entry.text == HOLDS[reason].question
        assert entry.case.recommendation == HOLDS[reason].recommendation
        assert entry.commands == ("amoeba carry-stop 1",)
        assert entry.run_on is None


def test_it_says_which_step_it_is_on_and_how_many_are_left(rig: MandateRig) -> None:
    rig.given()
    step = rig.step()
    rig.next(runs=[paused(step.run_id)])

    (entry,) = entries_in(rig)

    assert entry.case is not None and entry.case.mandate is not None
    shown = entry.case.mandate
    assert shown.step is not None
    assert (shown.step.slice, shown.step.phase, shown.step.run_id) == (
        100,
        StepPhase.DESIGN,
        step.run_id,
    )
    text = render_needs_you(result_in(rig), now=rig.now)
    assert "stalled: carrying on with 100, 6 steps left\n" in text
    assert "amoeba carry-stop 1\n" in text
    assert "amoeba answer" not in text
    assert "amoeba dismiss" not in text


def test_the_measure_does_not_count_a_hold(rig: MandateRig) -> None:
    rig.given()
    hold_it(rig)
    rig.later(LATER)

    assert all(period.reached == 0 for period in result_in(rig).measure)


def test_the_end_by_age_stalls_nothing_and_can_be_dismissed(rig: MandateRig) -> None:
    number = age_a_mandate(rig)

    entry = _case_entry(rig, number)

    assert entry.case is not None
    assert (entry.stalls, entry.case.mandate) == (Stalls.NONE, None)
    assert entry.commands == (f"amoeba dismiss case:{number}",)


def test_one_whose_time_is_over_is_not_listed_before_the_sweep_says_so(
    rig: MandateRig,
) -> None:
    rig.given()
    hold_it(rig)
    rig.later(OPEN_DAYS)

    assert entries_in(rig) == ()


# --- what its session handed over --------------------------------------------------


def test_a_question_of_the_session_stalls_the_mandate_that_waits_for_it(
    rig: MandateRig,
) -> None:
    rig.given()
    rig.later(LATER)
    number = rig.open(unjudged=CaseReason.TURN_LIMIT.value).case

    entry = _case_entry(rig, number)

    assert entry.stalls is Stalls.MANDATE
    assert entry.commands == (
        f'amoeba answer case:{number} --text "<your answer>"',
        "amoeba carry-stop 1",
    )

    # Once that mandate's time is over, it is a question like any other.
    rig.later(OPEN_DAYS - LATER)
    entry = _case_entry(rig, number)
    assert entry.stalls is not Stalls.MANDATE
    assert entry.commands[-1] == f"amoeba dismiss case:{number}"


# --- the run that a hold is about --------------------------------------------------


@pytest.mark.parametrize("reason", [HoldReason.RUN_PAUSED, HoldReason.REVIEW_FAILED])
def test_the_run_that_a_hold_asks_about_is_not_listed_beside_it(
    rig: MandateRig, reason: HoldReason
) -> None:
    rig.given()
    number = hold_it(rig, reason)
    asked_about = rig.mandate().hold_run
    assert asked_about is not None
    _machine_reports(
        rig, paused_run(asked_about, kind=None), paused_run("other", kind=None)
    )

    assert _paused_entries(rig) == ["other"]
    assert _case_entry(rig, number).stalls is Stalls.MANDATE

    # Lifted, the run is listed until it goes on or is resumed.
    rig.next(reading=GO_ON, runs=[paused(asked_about)])
    assert sorted(_paused_entries(rig)) == sorted([asked_about, "other"])


def test_a_later_hold_about_no_run_hides_none(rig: MandateRig) -> None:
    rig.given()
    hold_it(rig, HoldReason.RUN_PAUSED)
    rig.next(reading=GO_ON, runs=[paused("stuck")])
    hold_it(rig, HoldReason.STOP)
    assert rig.mandate().hold_run == "stuck"
    _machine_reports(rig, paused_run("stuck", kind=None))

    assert _paused_entries(rig) == ["stuck"]


def test_an_agents_paused_question_is_listed_once_and_holds_nothing(
    rig: MandateRig,
) -> None:
    rig.given()
    step = rig.step()
    with rig.store.write() as transaction:
        key = QuestionKey(step.run_id, PAUSED_AT)
        question = waiting_question(key, member_id=RECIPIENT)
        assert insert_question(transaction, question, now=rig.now)
    _machine_reports(rig, paused_run(step.run_id))

    reply = rig.next(runs=[paused(step.run_id, CheckpointKind.AGENT_QUESTION)])

    assert reply.rest is Rest.RUN_GOES
    # The session waits too, as any that ended its turn.
    about_the_run = [entry for entry in entries_in(rig) if entry.run is not None]
    assert [(entry.kind, entry.stalls) for entry in about_the_run] == [
        (NeedsYouKind.QUESTION, Stalls.RUN)
    ]
