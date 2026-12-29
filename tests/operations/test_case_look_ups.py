"""The judge's look-ups in the steps of a case: the repos it may look at, and what it
looked up (slice 322, D3, D6, D8)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from hub.call_support import machine_with_token
from store.case_support import look_up
from store.message_support import NOW
from store.seed import insert_checkout, insert_membership, insert_program

from amoeba.config.setting_types import JudgeRuntime
from amoeba.look_ups.models import LOOK_UPS_MAX, LookUp
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models_cases import CaseRepo, CaseSettleOutcome
from amoeba.store.case_look_ups import look_ups_of
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from amoeba.store.cases import CaseBasis
from amoeba.store.machines import ActingMachine, machine_id_by_name
from amoeba.store.programs import remove_member
from amoeba.store.store import Store
from operations.case_steps_support import CONFIG, CaseRig, settle_document
from operations.message_support import (
    CHECKOUT_PATH,
    RECIPIENT,
    RECIPIENT_NAME,
    SENDER,
    SENDER_NAME,
    STRANGER,
    THIRD,
    THIRD_NAME,
    open_message_store,
)

MARKER = "XQZMARKERXQZ"
OTHER_PROGRAM = "other"
KNOWN = look_up(1)
UNKNOWN = look_up(2, known=False)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> CaseRig:
    return CaseRig(store)


def _looked_up(rig: CaseRig, number: int) -> tuple[LookUp, ...]:
    with rig.store.read() as transaction:
        return look_ups_of(transaction, number)


def _here(member: str, name: str) -> CaseRepo:
    return CaseRepo(member=name, project_id=member, path=str(CHECKOUT_PATH))


# --- the terms ---------------------------------------------------------------


def test_the_judge_is_given_its_runtime_and_the_most_it_may_cost(rig: CaseRig) -> None:
    _, terms = rig.open_judged()

    assert terms.runtime is JudgeRuntime.CLAUDE_CODE
    assert terms.max_cost_usd == CONFIG.judge_max_cost_usd


def test_the_repos_are_its_programs_members_itself_first(rig: CaseRig) -> None:
    _, terms = rig.open_judged()

    assert terms.repos[0] == _here(RECIPIENT, RECIPIENT_NAME)
    others = sorted(terms.repos[1:], key=lambda repo: repo.member)
    assert others == [_here(SENDER, SENDER_NAME), _here(THIRD, THIRD_NAME)]


def test_a_member_of_two_programs_is_there_once(rig: CaseRig, store: Store) -> None:
    with store.write() as transaction:
        insert_program(
            transaction,
            program_id=OTHER_PROGRAM,
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )
        for member in (RECIPIENT, SENDER):
            insert_membership(
                transaction, member_id=member, program_id=OTHER_PROGRAM, added_at=NOW
            )

    _, terms = rig.open_judged()

    assert [repo.member for repo in terms.repos].count(SENDER_NAME) == 1
    assert len(terms.repos) == 3


def test_one_with_two_checkouts_has_the_first(rig: CaseRig, store: Store) -> None:
    with store.write() as transaction:
        insert_checkout(
            transaction,
            member_id=SENDER,
            cf_project_id="second-copy",
            path="/work/second",
            now=NOW,
        )

    _, terms = rig.open_judged()

    assert _here(SENDER, SENDER_NAME) in terms.repos
    assert len(terms.repos) == 3


def test_one_with_no_checkout_on_this_machine_has_only_its_name(
    rig: CaseRig, store: Store
) -> None:
    with store.write() as transaction:
        machine_with_token(transaction, "beta", "0" * 64, NOW)
        beta = machine_id_by_name(transaction, "beta")
        owner_id = transaction.acting("cases").owner_id
    assert beta is not None
    store.act_as(ActingMachine(beta, owner_id))
    with store.write() as transaction:
        insert_checkout(
            transaction,
            member_id=RECIPIENT,
            cf_project_id="on-beta",
            path="/beta/recipient",
            now=NOW,
        )

    _, terms = rig.open_judged(here={"project_id": "on-beta"})

    assert terms.repos[0] == CaseRepo(
        member=RECIPIENT_NAME, project_id="on-beta", path="/beta/recipient"
    )
    assert {(repo.project_id, repo.path) for repo in terms.repos[1:]} == {(None, None)}


def test_a_removed_member_is_not_there(rig: CaseRig, store: Store) -> None:
    with store.write() as transaction:
        remove_member(transaction, THIRD, NOW)

    _, terms = rig.open_judged()

    assert [repo.member for repo in terms.repos] == [RECIPIENT_NAME, SENDER_NAME]


@pytest.mark.parametrize(
    "here", [{"project_id": STRANGER}, {"not_a_project": "no project here"}]
)
def test_a_directory_of_no_member_gives_no_repo(
    rig: CaseRig, here: dict[str, str]
) -> None:
    _, terms = rig.open_judged(here=here)

    assert terms.repos == ()


# --- what it looked up -------------------------------------------------------


def test_a_known_look_up_is_what_a_decision_rests_on(rig: CaseRig) -> None:
    number, _ = rig.open_judged()
    rig.later(timedelta(seconds=9))

    outcome = rig.settle(number, look_ups=[KNOWN], rests_on=[1])

    assert outcome is CaseSettleOutcome.SETTLED
    assert rig.case(number).based_on == (
        CaseBasis(
            BasisKind.LOOK_UP,
            1,
            rig.now,
            "git_tags 0.9.0: v0.9.0, tagged 2026-11-19",
            None,
        ),
    )
    assert _looked_up(rig, number) == (KNOWN,)


def test_one_with_no_fact_is_what_was_asked(rig: CaseRig) -> None:
    number, _ = rig.open_judged()

    rig.settle(
        number, look_ups=[KNOWN.model_copy(update={"fact": ""})], rests_on=[1, 1]
    )

    assert [item.text for item in rig.case(number).based_on] == ["git_tags 0.9.0"]


@pytest.mark.parametrize("rests_on", [[2], [7], [0, -1, 99], []])
def test_one_that_is_unknown_or_was_not_asked_is_no_basis(
    rig: CaseRig, rests_on: list[int]
) -> None:
    number, _ = rig.open_judged()

    outcome = rig.settle(number, look_ups=[KNOWN, UNKNOWN], rests_on=rests_on)

    assert outcome is CaseSettleOutcome.SETTLED
    assert [item.kind for item in rig.case(number).based_on] == [BasisKind.JUDGMENT]
    assert _looked_up(rig, number) == (KNOWN, UNKNOWN)


@pytest.mark.parametrize(
    ("verdict", "reason"),
    [("for_pm", CaseReason.LEFT_TO_PM), ("failed", CaseReason.MODEL_FAILED)],
)
def test_a_case_that_is_his_keeps_its_look_ups(
    rig: CaseRig, verdict: str, reason: CaseReason
) -> None:
    number, _ = rig.open_judged()

    rig.settle(number, verdict=verdict, look_ups=[KNOWN, UNKNOWN], rests_on=[1])

    case = rig.case(number)
    assert (case.status.state, case.status.reason) == (CaseState.FOR_PM, reason)
    # What failed rests on nothing.
    assert len(case.based_on) == (1 if verdict == "for_pm" else 0)
    assert _looked_up(rig, number) == (KNOWN, UNKNOWN)


@pytest.mark.parametrize("verdict", ["settled", "for_pm", "failed"])
def test_with_the_switch_off_meanwhile_only_the_cost_and_look_ups_are_kept(
    rig: CaseRig, verdict: str
) -> None:
    number, _ = rig.open_judged()
    rig.configure(stand_in_decides=False)

    rig.settle(number, verdict=verdict, look_ups=[KNOWN], rests_on=[1])

    case = rig.case(number)
    assert case.status.reason is CaseReason.DECISIONS_STOPPED
    assert (case.decision, case.detail, case.based_on) == (None, None, ())
    assert (case.cost_usd, case.seconds) == (0.02, 7.5)
    assert _looked_up(rig, number) == (KNOWN,)


def test_a_late_judgement_changes_no_look_ups(rig: CaseRig) -> None:
    number, _ = rig.open_judged()
    rig.settle(number, look_ups=[KNOWN])

    assert rig.settle(number, look_ups=[UNKNOWN]) is CaseSettleOutcome.LATE

    assert _looked_up(rig, number) == (KNOWN,)


def test_as_many_as_a_judgement_may_make_are_kept(rig: CaseRig) -> None:
    number, _ = rig.open_judged()
    every = tuple(look_up(each) for each in range(1, LOOK_UPS_MAX + 1))

    rig.settle(number, look_ups=every, rests_on=list(range(1, LOOK_UPS_MAX + 1)))

    assert _looked_up(rig, number) == every
    assert len(rig.case(number).based_on) == LOOK_UPS_MAX


def _marked(number: int = 1, **changed: object) -> dict[str, object]:
    document = look_up().model_dump(mode="json")
    return document | {"number": number, "answer": MARKER} | changed


@pytest.mark.parametrize(
    "changed",
    [
        {"look_ups": [_marked(min(n, 20)) for n in range(1, LOOK_UPS_MAX + 2)]},
        {"look_ups": [_marked(LOOK_UPS_MAX + 1)]},
        {"look_ups": [_marked(1), _marked(1)]},
        {"look_ups": [_marked(2), _marked(1)]},
        {"look_ups": [_marked(name=MARKER)]},
        {"look_ups": [_marked(answer=MARKER * 200)]},
        {"look_ups": [_marked(fact=MARKER * 20)]},
        {"look_ups": [_marked(more=MARKER)]},
        {"look_ups": [_marked()], "rests_on": [MARKER]},
        {"look_ups": [_marked()], "rests_on": [1] * (LOOK_UPS_MAX + 1)},
    ],
)
def test_refused_look_ups_quote_nothing(rig: CaseRig, changed: dict[str, Any]) -> None:
    number, _ = rig.open_judged()

    with pytest.raises(StepDocumentError) as error:
        rig.run("case_settle", settle_document(number) | changed)

    assert MARKER not in str(error.value)
    assert _looked_up(rig, number) == ()
