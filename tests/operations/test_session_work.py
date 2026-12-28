"""``session``: the questions and runs of its checkout (slice 382, D3, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.decision_support import CORE
from store.question_support import NOW
from store.seed import insert_answer, insert_checkout

from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.session_models import SESSION_LIST_LIMIT, SessionQuestion
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.store import Store
from amoeba.store.vocabulary import QuestionState
from operations.session_page_rig import (
    ONE,
    ONES_TWIN,
    TWO,
    ask,
    become_beta,
    open_run,
    page,
    put_runs_text,
    questions_on,
    report,
    report_runs,
    runs_on,
    seeded_store,
    tick,
)

#: ``seed_programs`` registers it for ``CORE``.
HERE = f"/work/{CORE}"
SECOND_CHECKOUT = "/work/member-core-second"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with seeded_store(tmp_path) as opened:
        yield opened


def _register(store: Store, path: str) -> None:
    with store.write() as transaction:
        insert_checkout(
            transaction, member_id=CORE, cf_project_id=path, path=path, now=NOW
        )


def test_a_question_comes_with_its_latest_answer_or_nulls(store: Store) -> None:
    tick(store)
    ask(store, "open")
    key = ask(store, "answered", state=QuestionState.ANSWERED)
    with store.write() as transaction:
        for answer in ("the first", "the second"):
            insert_answer(
                transaction,
                run_id=key.run_id,
                paused_at=key.paused_at,
                answered_by=AnsweredBy.PM,
                answer=answer,
                recorded_at=NOW,
                resume_outcome=None,
            )

    result = page(store)

    unanswered, answered = result.questions
    assert unanswered == SessionQuestion(
        run_id="open",
        paused_at=key.paused_at,
        question="open?",
        slice_label=unanswered.slice_label,
        state=QuestionState.WAITING_ON_PM,
        claimed_at=NOW,
        updated_at=NOW,
        answered_by=None,
        answer=None,
        recorded_at=None,
    )
    assert (answered.answered_by, answered.answer, answered.recorded_at) == (
        AnsweredBy.PM,
        "the second",
        NOW,
    )
    assert result.notice == QUOTED_DATA_NOTICE


def test_two_sessions_in_one_checkout_have_the_same_questions_and_runs(
    store: Store,
) -> None:
    tick(store, ONE, directory=HERE)
    tick(store, ONES_TWIN, directory=f"{HERE}/page")
    ask(store, "asked", checkout=f"{HERE}/src")
    report_runs(store, open_run("run", HERE))

    first, second = page(store, ONE), page(store, ONES_TWIN)

    assert questions_on(first) == questions_on(second) == ["asked"]
    assert runs_on(first) == runs_on(second) == ["run"]
    assert first.runs_reported_at == NOW
    assert first.notice == QUOTED_DATA_NOTICE


def test_each_checkout_of_a_member_has_its_own_questions_and_runs(store: Store) -> None:
    _register(store, SECOND_CHECKOUT)
    tick(store, ONE, directory=HERE)
    tick(store, TWO, directory=SECOND_CHECKOUT)
    ask(store, "first-asks", checkout=HERE)
    ask(store, "second-asks", checkout=SECOND_CHECKOUT)
    report_runs(
        store, open_run("first-runs", HERE), open_run("second-runs", SECOND_CHECKOUT)
    )

    first, second = page(store, ONE), page(store, TWO)

    assert (questions_on(first), runs_on(first)) == (["first-asks"], ["first-runs"])
    assert (questions_on(second), runs_on(second)) == (
        ["second-asks"],
        ["second-runs"],
    )


def test_one_path_on_two_machines_is_two_checkouts(store: Store) -> None:
    tick(store, ONE, directory=HERE)
    ask(store, "local-asks")
    report_runs(store, open_run("local-runs", HERE))
    become_beta(store)
    _register(store, HERE)
    tick(store, TWO, directory=HERE)
    ask(store, "beta-asks")
    report_runs(store, open_run("beta-runs", HERE))

    # Beta asks for both: which machine asks changes nothing.
    local, beta = page(store, ONE), page(store, TWO)

    assert (questions_on(local), runs_on(local)) == (["local-asks"], ["local-runs"])
    assert (questions_on(beta), runs_on(beta)) == (["beta-asks"], ["beta-runs"])


def test_a_run_with_no_directory_is_on_no_page(store: Store) -> None:
    tick(store)
    report_runs(store, open_run("nowhere", None), open_run("here", HERE))

    assert runs_on(page(store)) == ["here"]


def test_a_run_and_a_session_started_through_a_link_meet(
    store: Store, tmp_path: Path
) -> None:
    checkout = tmp_path / "checkout"
    (checkout / "src").mkdir(parents=True)
    link = tmp_path / "link"
    link.symlink_to(checkout)
    _register(store, str(checkout.resolve()))
    # Both are resolved on their machine, by the tick and by the run gather.
    tick(store, directory=str(link.resolve()))
    report_runs(store, open_run("linked", str((link / "src").resolve())))

    assert runs_on(page(store)) == ["linked"]


@pytest.mark.parametrize("extra", [0, 1])
def test_the_questions_are_cut_and_an_open_one_is_first(
    store: Store, extra: int
) -> None:
    tick(store)
    ask(store, "open")
    ended = (QuestionState.ANSWERED, QuestionState.CLOSED)
    for number in range(1, SESSION_LIST_LIMIT + extra):
        ask(store, f"ended-{number}", state=ended[number % 2], minutes=number)

    result = page(store)

    assert len(result.questions) == SESSION_LIST_LIMIT
    assert result.questions[0].run_id == "open"
    assert result.questions_more is bool(extra)


def test_a_runs_report_that_cannot_be_read_says_so(store: Store) -> None:
    tick(store)
    report(store, "A line")
    ask(store, "asked")
    put_runs_text(store, '{"open_runs": "none"}')

    result = page(store)

    assert result.runs_problem is not None
    assert "open_runs" in result.runs_problem
    assert (result.runs, result.runs_reported_at) == ((), NOW)
    assert questions_on(result) == ["asked"]
    assert len(result.reports) == 1


def test_an_ended_session_has_no_questions_or_runs(store: Store) -> None:
    tick(store, beat_ago=10_000_000)
    report(store, None)
    ask(store, "asked")
    report_runs(store, open_run("run", HERE))

    result = page(store)

    assert result.ended is not None
    assert (result.questions, result.runs) == ((), ())
    assert (result.runs_reported_at, result.notice) == (None, None)


def test_a_machine_that_never_reported_runs_has_no_time(store: Store) -> None:
    tick(store)

    result = page(store)

    assert (result.runs, result.runs_reported_at, result.runs_problem) == (
        (),
        None,
        None,
    )
