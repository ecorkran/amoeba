"""``mandate_look`` and ``mandate_next`` on the hub's own rows (slice 325, D5, D7).
Which row of D5's table fits is tested in ``test_mandate_next.py``: here, what the hub
stores for each outcome and what it answers."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator, Sequence
from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.operations.mandate_outcomes import Rest
from amoeba.operations.mandate_parts import StopPart
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models_mandates import (
    AGENT_SAID_MAX_CHARS,
    MandateNextReply,
    NextOutcome,
)
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.cases import Case
from amoeba.store.mandate_ends import end
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
)
from amoeba.store.mandates import set_lost_at
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import Door
from operations.case_steps_support import (
    CONFIG,
    CONVERSATION,
    KEEP_DAYS,
    OPEN_DAYS,
)
from operations.mandate_looks import (
    FAILED,
    GO_ON,
    HOLD,
    NEITHER,
    paused,
    run,
)
from operations.mandate_rig import MandateRig
from operations.message_support import open_message_store
from operations.plan_reports import designed, finished, plan_of, untouched

LATER = timedelta(hours=1)
MARKER = "XQZMARKERXQZ"
ONE_DESIGNED = plan_of(designed(100), untouched(101))


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _nothing(reply: MandateNextReply) -> Rest | None:
    assert (reply.outcome, reply.step) == (NextOutcome.NOTHING, None)
    return reply.rest


def _held(rig: MandateRig, reply: MandateNextReply) -> tuple[HoldReason, Case]:
    """Why the mandate is held, and the case that asks the user."""
    assert reply.outcome is NextOutcome.HELD
    assert reply.mandate is not None
    hold = reply.mandate.hold
    assert hold is not None
    case = rig.case(hold.case)
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.MANDATE_HELD,
    )
    assert case.question == hold.question
    return hold.reason, case


# --- the look ----------------------------------------------------------------------


def test_a_conversation_that_carries_nothing_is_told_so(rig: MandateRig) -> None:
    assert rig.look() is None

    rig.given()

    assert rig.look("another") is None


def test_the_look_brings_the_mandate_and_what_the_next_one_needs(
    rig: MandateRig,
) -> None:
    before = rig.write_on_page("before it")
    order = rig.say("entry-1", "carry on")
    given = rig.given(order)
    first, second = rig.write_on_page("wait"), rig.write_on_page("no, go on")

    looked = rig.look()

    assert looked is not None
    assert looked.mandate == given
    assert (looked.read.entry, looked.read.page_said) == ("entry-1", order)
    assert before < order
    assert [each.record.id for each in looked.page_words] == [second, first]
    assert looked.page_words_left_out is False
    assert looked.limits.model == CONFIG.judge_check_model


def test_a_look_reads_by_indexes_alone(
    rig: MandateRig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every session makes this call at each end of a turn."""
    rig.given()
    rig.write_on_page("Go on.")
    rig.next()
    read: list[tuple[str, Sequence[object]]] = []
    execute = Transaction.execute

    def noting(
        transaction: Transaction, statement: str, parameters: Sequence[object] = ()
    ) -> sqlite3.Cursor:
        read.append((statement, parameters))
        return execute(transaction, statement, parameters)

    with monkeypatch.context() as patched:
        patched.setattr(Transaction, "execute", noting)
        assert rig.look() is not None

    selects = [each for each in read if each[0].lstrip().startswith(("SELECT", "WITH"))]
    assert selects
    with rig.store.read() as transaction:
        for statement, parameters in selects:
            plan = [
                str(row[3])
                for row in transaction.execute(
                    f"EXPLAIN QUERY PLAN {statement}", parameters
                )
            ]
            # A subquery's own rows, which an index found, are scanned.
            scans = {step.split()[1] for step in plan if step.startswith("SCAN ")}
            assert scans <= {"CONSTANT", "page"}, (statement, plan)


def test_the_terms_of_a_case_bring_the_same(rig: MandateRig) -> None:
    _, none = rig.open_judged()
    rig.given()

    _, terms = rig.open_judged()

    assert none.mandate is None
    assert terms.mandate is not None
    assert terms.mandate == rig.look()


def test_with_decisions_stopped_nothing_is_brought_or_claimed(
    rig: MandateRig,
) -> None:
    rig.given()
    looked = rig.look()
    rig.configure(stand_in_decides=False)

    assert rig.look() is None
    assert _nothing(rig.next(looked=looked)) is Rest.NOT_NOW
    assert rig.steps() == ()

    rig.configure(stand_in_decides=True)
    assert rig.step().slice == 100


# --- claiming ----------------------------------------------------------------------


def test_the_first_step_is_claimed_with_a_run_of_its_own(rig: MandateRig) -> None:
    rig.given()
    rig.later(LATER)

    reply = rig.next(ONE_DESIGNED)

    assert reply.step is not None
    assert reply.mandate is not None
    (step,) = rig.steps()
    assert (step.slice, step.phase, step.state) == (
        100,
        StepPhase.TASKS,
        StepState.CLAIMED,
    )
    assert (reply.step.slice, reply.step.phase) == (step.slice, step.phase)
    assert (reply.step.number, reply.step.run_id) == (1, step.run_id)
    assert reply.step.resumes is False
    assert reply.mandate.steps_left == rig.mandate().steps_left == 5
    assert rig.mandate().closes_at == rig.now + OPEN_DAYS


def test_a_lost_reply_gives_the_same_step_and_then_it_is_held(
    rig: MandateRig,
) -> None:
    """There is no run, so its command is given once more, and then he is asked."""
    rig.given()
    first = rig.step()

    assert rig.step() == first
    reason, case = _held(rig, rig.next(agent_said="I will not start that."))

    assert reason is HoldReason.NOT_STARTED
    assert case.question is not None
    assert '"I will not start that."' in case.question
    (step,) = rig.steps()
    assert (step.given, step.state) == (2, StepState.CLAIMED)


def test_a_step_that_is_done_is_closed_and_the_next_one_claimed_at_once(
    rig: MandateRig,
) -> None:
    rig.given()
    first = rig.step()
    rig.later(LATER)

    second = rig.step(ONE_DESIGNED, runs=[run(first.run_id, "completed")])

    done, claimed = rig.steps()
    assert (done.state, done.ended_at) == (StepState.DONE, rig.now)
    assert (claimed.state, claimed.run_id) == (StepState.CLAIMED, second.run_id)
    assert (second.number, second.phase) == (2, StepPhase.TASKS)
    assert second.run_id != first.run_id


def test_while_its_run_goes_nothing_happens_but_that_it_ages_later(
    rig: MandateRig,
) -> None:
    rig.given()
    step = rig.step()
    rig.later(LATER)

    assert _nothing(rig.next(runs=[run(step.run_id)])) is Rest.RUN_GOES

    assert rig.mandate().closes_at == rig.now + OPEN_DAYS
    assert len(rig.steps()) == 1


def test_with_no_step_left_it_ends(rig: MandateRig) -> None:
    rig.given()

    reply = rig.next(plan_of(finished(100), finished(101)))

    assert reply.outcome is NextOutcome.FINISHED
    assert reply.mandate is not None
    assert (reply.mandate.state, reply.mandate.end_reason) == (
        MandateState.ENDED,
        MandateEnd.FINISHED,
    )
    assert (reply.mandate.steps_left, reply.mandate.session_lives) == (0, None)
    assert rig.look() is None


# --- between the look and the claim ------------------------------------------------


def test_one_that_was_stopped_after_the_look_claims_nothing(rig: MandateRig) -> None:
    rig.given()
    looked = rig.look()
    mandate = rig.mandate()
    with rig.store.write() as transaction:
        end(transaction, mandate, MandateEnd.WITHDRAWN, rig.now, door=Door.CLI)

    reply = rig.next(looked=looked)

    assert (_nothing(reply), reply.mandate) == (Rest.NOT_NOW, None)
    assert rig.steps() == ()


def test_another_that_the_session_carries_by_then_has_a_plan_of_its_own(
    rig: MandateRig,
) -> None:
    rig.given()
    looked = rig.look()
    rig.given()

    assert _nothing(rig.next(looked=looked)) is Rest.NOT_NOW
    assert rig.steps(2) == ()


def test_words_after_the_look_wait_for_the_next_one(rig: MandateRig) -> None:
    rig.given()
    looked = rig.look()

    assert _nothing(rig.next(looked=looked, wrote_after=True)) is Rest.NOT_NOW

    number = rig.write_on_page("wait")
    assert _nothing(rig.next(looked=looked)) is Rest.NOT_NOW
    assert rig.steps() == ()

    reason, _ = _held(rig, rig.next(reading=HOLD))
    assert reason is HoldReason.HE_WROTE
    assert rig.mandate().read.page_said == number


def test_one_whose_time_is_over_is_ended_by_the_call(rig: MandateRig) -> None:
    rig.given()
    looked = rig.look()
    rig.later(OPEN_DAYS)

    assert _nothing(rig.next(looked=looked)) is Rest.NOT_NOW
    assert rig.mandate().end_reason is MandateEnd.AGED


# --- what waits --------------------------------------------------------------------


def test_a_case_of_the_session_keeps_it_waiting_as_long_as_it_waits(
    rig: MandateRig,
) -> None:
    rig.given()
    rig.step()
    rig.later(LATER)
    number = rig.open(unjudged=CaseReason.TURN_LIMIT.value).case
    entry = {"entry": "entry-9", "page_said": 9}

    reply = rig.next(ONE_DESIGNED, reading=NEITHER, read=entry)

    assert _nothing(reply) is Rest.CASE_WAITS
    assert rig.mandate().closes_at == rig.case(number).closes_at
    assert [step.state for step in rig.steps()] == [StepState.DONE]
    # What he typed before that case is still read after it.
    assert rig.mandate().read.entry != "entry-9"

    rig.say("entry-9", "Do it.")
    assert rig.step(ONE_DESIGNED, reading=NEITHER, read=entry).phase is StepPhase.TASKS
    assert rig.mandate().read.entry == "entry-9"


# --- holds, and what lifts them ----------------------------------------------------


def test_a_hold_opens_a_case_that_waits_as_long_as_the_mandate(
    rig: MandateRig,
) -> None:
    rig.given(parts={"stops": [{"slice": 100}]})
    rig.later(LATER)

    reason, case = _held(rig, rig.next())

    assert reason is HoldReason.STOP
    assert rig.mandate().hold_detail == "100:design"
    assert case.opening.conversation_id == CONVERSATION
    assert case.closes_at == rig.mandate().closes_at == rig.now + OPEN_DAYS
    assert case.expires_at == rig.now + KEEP_DAYS
    # The next end of a turn changes nothing.
    assert _nothing(rig.next()) is Rest.STILL_HELD
    assert rig.count() == 1


def test_his_words_lift_it_and_the_step_is_claimed_at_once(rig: MandateRig) -> None:
    rig.given(parts={"stops": [{"slice": 100}]})
    _, case = _held(rig, rig.next())

    assert _nothing(rig.next(reading=NEITHER)) is Rest.STILL_HELD
    reply = rig.next(reading=GO_ON)

    assert reply.step is not None
    assert reply.mandate is not None
    assert reply.mandate.parts.stops == (StopPart(slice=100, passed=True),)
    closed = rig.case(case.case_id)
    assert (closed.status.closed_reason, closed.closed_words, closed.closed_via) == (
        CaseClosedReason.HE_WROTE,
        GO_ON.words,
        None,
    )


def test_a_paused_run_is_resumed_on_his_word_and_can_hold_it_again(
    rig: MandateRig,
) -> None:
    rig.given()
    step = rig.step()
    stuck = [paused(step.run_id)]
    reason, _ = _held(rig, rig.next(runs=stuck))
    assert reason is HoldReason.RUN_PAUSED

    again = rig.step(runs=stuck, reading=GO_ON)

    assert (again.run_id, again.resumes) == (step.run_id, True)
    assert [one.state for one in rig.steps()] == [StepState.FAILED, StepState.CLAIMED]
    # It was given to be resumed, so when it is paused once more he is asked again.
    assert rig.mandate().hold_run is None
    assert _held(rig, rig.next(runs=stuck))[0] is HoldReason.RUN_PAUSED


def test_after_his_word_only_the_runs_he_was_asked_about_are_passed_over(
    rig: MandateRig,
) -> None:
    rig.given()
    asked_about = [paused("other"), paused("third")]
    _held(rig, rig.next(runs=asked_about))
    assert rig.mandate().hold_also == ("third",)

    reply = rig.next(runs=[*asked_about, paused("later")], reading=GO_ON)

    reason, case = _held(rig, reply)
    assert reason is HoldReason.RUN_PAUSED
    assert case.question is not None
    assert "later" in case.question
    assert (rig.mandate().hold_run, rig.steps()) == ("later", ())
    # Asked about all three, his word lets the step be claimed.
    everything = [*asked_about, paused("later")]
    assert rig.step(runs=everything, reading=GO_ON).slice == 100


def test_a_run_named_beside_it_that_went_on_can_hold_it_again(rig: MandateRig) -> None:
    rig.given()
    both = [paused("other"), paused("third")]
    _held(rig, rig.next(runs=both))

    went_on = [paused("other"), run("third")]
    assert _nothing(rig.next(runs=went_on, reading=GO_ON)) is Rest.RUN_GOES
    assert (rig.mandate().hold_run, rig.mandate().hold_also) == ("other", ())

    _held(rig, rig.next(runs=both))
    assert rig.mandate().hold_run == "third"


@pytest.mark.parametrize("its_own", [True, False])
def test_a_run_named_beside_it_is_passed_over_though_that_one_went_on(
    rig: MandateRig, its_own: bool
) -> None:
    """Whether the run of the hold is claimed again or goes on by itself."""
    rig.given()
    first = rig.step().run_id if its_own else "first"
    both = [paused(first), paused("other")]
    _held(rig, rig.next(runs=both))
    assert (rig.mandate().hold_run, rig.mandate().hold_also) == (first, ("other",))

    rig.step(runs=both, reading=GO_ON)
    reply = rig.next(runs=[run(first), paused("other")])

    assert _nothing(reply) is Rest.RUN_GOES
    assert (rig.mandate().hold_run, rig.mandate().hold_also) == (None, ("other",))
    # Nothing holds it for the other one, until that was seen in another state too.
    designed = [run(first, "completed"), paused("other")]
    assert rig.step(ONE_DESIGNED, runs=designed).phase is StepPhase.TASKS
    assert _nothing(rig.next(ONE_DESIGNED, runs=[run("other")])) is Rest.RUN_GOES
    assert rig.mandate().hold_also == ()
    assert _held(rig, rig.next(ONE_DESIGNED, runs=[paused("other")]))[0] is (
        HoldReason.RUN_PAUSED
    )


@pytest.mark.parametrize("its_own", [True, False])
def test_a_run_named_in_a_question_without_an_answer_is_asked_about(
    rig: MandateRig, its_own: bool
) -> None:
    """The run of the hold goes on by itself, and the other one is still paused."""
    rig.given()
    first = rig.step().run_id if its_own else "first"
    _held(rig, rig.next(runs=[paused(first), paused("other")]))

    assert _nothing(rig.next(runs=[run(first), paused("other")])) is Rest.RUN_GOES
    assert (rig.mandate().hold_run, rig.mandate().hold_also) == (None, ())

    designed = [run(first, "completed"), paused("other")]
    reason, _ = _held(rig, rig.next(ONE_DESIGNED, runs=designed))
    assert (reason, rig.mandate().hold_run) == (HoldReason.RUN_PAUSED, "other")


def test_a_pause_that_is_over_lifts_its_hold_by_itself(rig: MandateRig) -> None:
    rig.given()
    step = rig.step()
    _, case = _held(rig, rig.next(runs=[paused(step.run_id, "usage_limit")]))

    assert _nothing(rig.next(runs=[run(step.run_id)])) is Rest.RUN_GOES

    assert rig.case(case.case_id).status.closed_reason is CaseClosedReason.MOVED_ON
    mandate = rig.mandate()
    assert (mandate.state, mandate.hold_run) == (MandateState.STANDING, None)


def test_a_run_that_ended_without_its_step_ends_the_attempt(rig: MandateRig) -> None:
    rig.given()
    step = rig.step()
    ended = [run(step.run_id, "completed")]

    reason, _ = _held(rig, rig.next(runs=ended))

    assert reason is HoldReason.NOT_MOVED
    assert [one.state for one in rig.steps()] == [StepState.FAILED]
    again = rig.step(runs=ended, reading=GO_ON)
    assert (again.resumes, again.number) == (False, 2)
    assert again.run_id != step.run_id


def test_words_that_could_not_be_read_hold_it_and_stay_unread(rig: MandateRig) -> None:
    rig.given()
    read = rig.mandate().read
    entry = {"entry": "entry-9", "page_said": 9}

    reason, case = _held(rig, rig.next(reading=FAILED, read=entry))

    assert reason is HoldReason.UNREADABLE
    assert rig.mandate().read == read

    reason, _ = _held(rig, rig.next(reading=HOLD, read=entry))
    assert reason is HoldReason.HE_WROTE
    assert rig.case(case.case_id).status.closed_reason is CaseClosedReason.MOVED_ON
    assert rig.mandate().read.entry == "entry-9"


def test_a_session_that_was_thought_gone_is_back_with_its_next_look(
    rig: MandateRig,
) -> None:
    rig.given()
    with rig.store.write() as transaction:
        set_lost_at(transaction, 1, rig.now)
    rig.later(timedelta(seconds=CONFIG.session_silent_seconds))

    # The call itself is the sign of life: the sweep in it holds nothing.
    assert rig.step().slice == 100
    assert rig.count() == 0


# --- the document ------------------------------------------------------------------


@pytest.mark.parametrize(
    "changed",
    [
        {"agent_said": MARKER * AGENT_SAID_MAX_CHARS},
        {"agent_said": ""},
        {"reading": {"says": "go_on", "words": MARKER * 1000}},
        {"read": {"entry": f"{MARKER} {MARKER}", "page_said": None}},
        {"mandate": 0},
    ],
)
def test_a_document_that_does_not_fit_is_refused_without_its_words(
    rig: MandateRig, changed: dict[str, object]
) -> None:
    rig.given()

    with pytest.raises(StepDocumentError) as raised:
        rig.run("mandate_next", rig.next_document() | changed)

    assert MARKER not in str(raised.value)
