"""``case_open``, ``case_settle`` and ``case_decline`` (slice 320, D2, D3, D10)."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from hub.call_support import machine_with_token
from store.message_support import NOW, PROGRAM

from amoeba.operations.said_models import SAID_LIST_LIMIT
from amoeba.operations.stand_in import MESSAGE_MAX_CHARS, REQUEST_MAX_CHARS
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models_cases import (
    CASE_TEXT_MAX_CHARS,
    SEEN_ENTRIES_MAX,
    CaseDeclineOutcome,
    CaseSettleOutcome,
)
from amoeba.store.case_values import BasisKind, CaseNeeds, CaseReason, CaseState
from amoeba.store.cases import CaseBasis, CaseStatus
from amoeba.store.machines import (
    LOCAL_MACHINE_NAME,
    ActingMachine,
    machine_id_by_name,
)
from amoeba.store.said import delete_expired_said
from amoeba.store.standing import give_standing, withdraw_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import StandingReach
from operations.case_steps_support import (
    ASKED,
    CONFIG,
    CONVERSATION,
    DECISION,
    JUDGED_FOR,
    KEEP_DAYS,
    OPEN_DAYS,
    SEEN_ENTRY,
    CaseRig,
    open_document,
    said_numbers,
    settle_document,
)
from operations.message_support import RECIPIENT, SENDER, STRANGER, open_message_store

MARKER = "XQZMARKERXQZ"
TICK = timedelta(microseconds=1)
NO_MEMBER = {"not_a_project": "no project here"}


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> CaseRig:
    return CaseRig(store)


def _standing(
    store: Store,
    text: str,
    reach: StandingReach = StandingReach.ALL,
    where: str | None = None,
) -> int:
    program = where if reach is StandingReach.PROGRAM else None
    member = where if reach is StandingReach.MEMBER else None
    with store.write() as transaction:
        number, _ = give_standing(transaction, text, reach, program, member, NOW)
    return number


# --- opening -----------------------------------------------------------------


def test_an_opening_keeps_the_case_and_gives_the_judge_its_terms(
    rig: CaseRig, store: Store
) -> None:
    ruling = _standing(store, "Always review first.")
    words = rig.say("entry-old", "Do the slice.")

    number, terms = rig.open_judged()

    assert (terms.model, terms.seconds) == ("judge-model", CONFIG.judge_turn_seconds)
    assert [(row.number, row.reach, row.text) for row in terms.standing] == [
        (ruling, StandingReach.ALL, "Always review first.")
    ]
    assert terms.standing[0].given_at == NOW
    assert said_numbers(terms.said) == [words]
    case = rig.case(number)
    assert case.status == CaseStatus(CaseState.JUDGING, None, None, NOW)
    assert (case.opening.member_id, case.machine) == (RECIPIENT, LOCAL_MACHINE_NAME)
    assert (case.opening.asked, case.opening.directory) == (ASKED, "/work")
    assert case.opening.seen_entries == (SEEN_ENTRY,)
    assert [shown.text for shown in case.opening.requests] == [
        "Implement the slice.",
        "Go on.",
    ]
    assert case.model == "judge-model"
    assert case.judge_by == NOW + JUDGED_FOR
    assert case.closes_at == NOW + JUDGED_FOR + OPEN_DAYS
    assert case.expires_at == NOW + KEEP_DAYS


@pytest.mark.parametrize(
    ("unjudged", "here"),
    [
        (CaseReason.TURN_LIMIT, {"project_id": RECIPIENT}),
        (CaseReason.OTHER_HOOK, NO_MEMBER),
        (CaseReason.MEMBER_UNKNOWN, None),
    ],
)
def test_a_case_nobody_judges_has_no_terms(
    rig: CaseRig, unjudged: CaseReason, here: object
) -> None:
    reply = rig.open(unjudged=unjudged.value, here=here)

    assert reply.terms is None
    case = rig.case(reply.case)
    assert case.status == CaseStatus(CaseState.FOR_PM, unjudged, None, NOW)
    assert (case.judge_by, case.model) == (None, None)
    assert case.closes_at == NOW + OPEN_DAYS


@pytest.mark.parametrize("unjudged", [None, "turn_limit"])
def test_with_the_switch_off_the_reason_is_that_whatever_the_hook_says(
    rig: CaseRig, unjudged: str | None
) -> None:
    rig.configure(stand_in_decides=False)

    reply = rig.open(unjudged=unjudged)

    assert reply.terms is None
    assert rig.case(reply.case).status.reason is CaseReason.DECISIONS_STOPPED


@pytest.mark.parametrize(
    ("here", "member", "reaching"),
    [
        pytest.param(
            {"project_id": RECIPIENT},
            RECIPIENT,
            ["everything", "its program", "it alone"],
            id="its-member",
        ),
        pytest.param(
            {"project_id": SENDER}, SENDER, ["everything", "its program"], id="program"
        ),
        pytest.param({"project_id": STRANGER}, None, ["everything"], id="no-member"),
        pytest.param(NO_MEMBER, None, ["everything"], id="no-project"),
    ],
)
def test_the_judge_is_given_only_the_answers_that_reach_there(
    rig: CaseRig,
    store: Store,
    here: dict[str, str],
    member: str | None,
    reaching: list[str],
) -> None:
    with store.write() as transaction:
        transaction.execute(
            "INSERT INTO programs SELECT 'other', concept_member, concept_path, "
            "registered_at, updated_at, owner_id FROM programs LIMIT 1"
        )
    _standing(store, "everything")
    _standing(store, "its program", StandingReach.PROGRAM, PROGRAM)
    _standing(store, "it alone", StandingReach.MEMBER, RECIPIENT)
    _standing(store, "another program", StandingReach.PROGRAM, "other")
    withdrawn = _standing(store, "withdrawn")
    with store.write() as transaction:
        withdraw_standing(transaction, withdrawn, "changed my mind", NOW)

    number, terms = rig.open_judged(here=here)

    assert [row.text for row in terms.standing] == reaching
    assert rig.case(number).opening.member_id == member


def test_the_judge_is_given_the_sessions_newest_words(rig: CaseRig) -> None:
    numbers = [rig.say(f"entry-{n}") for n in range(SAID_LIST_LIMIT + 2)]
    rig.say("entry-elsewhere", conversation="conversation-2")

    _, terms = rig.open_judged()

    assert said_numbers(terms.said) == numbers[:1:-1]


def test_an_opening_sweeps_what_is_due(rig: CaseRig) -> None:
    rig.open(unjudged="turn_limit")
    rig.later(KEEP_DAYS)

    rig.open(unjudged="turn_limit")
    assert rig.count() == 1


# --- settling ----------------------------------------------------------------


def test_a_settled_case_is_on_record_with_its_cost(rig: CaseRig) -> None:
    number, _ = rig.open_judged()
    rig.later(timedelta(seconds=9))

    assert rig.settle(number) is CaseSettleOutcome.SETTLED

    case = rig.case(number)
    assert case.status == CaseStatus(CaseState.SETTLED, None, None, rig.now)
    assert (case.decision, case.detail) == (DECISION, None)
    assert (case.cost_usd, case.seconds, case.decision_no) == (0.02, 7.5, 1)


def test_a_reply_with_no_cost_is_kept_without_one(rig: CaseRig) -> None:
    number, _ = rig.open_judged()

    rig.settle(number, cost_usd=None, seconds=None)

    assert (rig.case(number).cost_usd, rig.case(number).seconds) == (None, None)


def test_a_case_left_to_him_keeps_why(rig: CaseRig) -> None:
    number, _ = rig.open_judged()
    rig.later(timedelta(seconds=9))

    outcome = rig.settle(number, verdict="for_pm", text="It costs money.")

    assert outcome is CaseSettleOutcome.FOR_PM
    case = rig.case(number)
    assert case.status == CaseStatus(
        CaseState.FOR_PM, CaseReason.LEFT_TO_PM, None, rig.now
    )
    assert (case.decision, case.detail) == ("It costs money.", None)
    assert case.closes_at == rig.now + OPEN_DAYS


def test_a_case_left_to_him_keeps_what_the_question_needs(rig: CaseRig) -> None:
    said = {"question": "Release 0.9.0 now?", "recommendation": "Release 0.9.0."}
    release, _ = rig.open_judged()
    rig.settle(release, verdict="for_pm", needs="release", **said)
    plain, _ = rig.open_judged()
    rig.settle(plain, verdict="for_pm")

    case = rig.case(release)
    assert (case.needs, case.question, case.recommendation) == (
        CaseNeeds.RELEASE,
        "Release 0.9.0 now?",
        "Release 0.9.0.",
    )
    # A slip never hides a question: with no word of what it needs it is a decision.
    case = rig.case(plain)
    assert (case.needs, case.question, case.recommendation) == (
        CaseNeeds.DECISION,
        None,
        None,
    )


@pytest.mark.parametrize("verdict", ["settled", "failed"])
def test_another_verdict_keeps_no_needs(rig: CaseRig, verdict: str) -> None:
    number, _ = rig.open_judged()
    rig.settle(number, verdict=verdict)

    assert rig.case(number).needs is None


@pytest.mark.parametrize(
    "changed",
    [{"needs": "nothing"}, {"question": MARKER}, {"recommendation": MARKER}],
)
@pytest.mark.parametrize("verdict", ["settled", "failed"])
def test_what_a_question_needs_is_refused_with_another_verdict(
    rig: CaseRig, verdict: str, changed: dict[str, str]
) -> None:
    number, _ = rig.open_judged()

    with pytest.raises(StepDocumentError, match="null but with for_pm") as error:
        rig.settle(number, verdict=verdict, **changed)

    assert MARKER not in str(error.value)
    assert rig.case(number).status.state is CaseState.JUDGING


def test_a_failed_judgement_keeps_what_failed(rig: CaseRig, store: Store) -> None:
    ruling = _standing(store, "Always review first.")
    number, _ = rig.open_judged()

    outcome = rig.settle(
        number, verdict="failed", text="the model call exited 1", standing=ruling
    )

    assert outcome is CaseSettleOutcome.FOR_PM
    case = rig.case(number)
    assert case.status.reason is CaseReason.MODEL_FAILED
    assert (case.decision, case.detail) == (None, "the model call exited 1")
    assert case.based_on == ()


def test_a_decision_keeps_the_words_it_rests_on(rig: CaseRig, store: Store) -> None:
    ruling = _standing(store, "Always review first.")
    words = rig.say("entry-old", "Yes, always.", question="Review each time?")
    number, _ = rig.open_judged()

    rig.settle(number, standing=ruling, said=words)
    basis = (
        CaseBasis(BasisKind.STANDING, ruling, NOW, "Always review first.", None),
        CaseBasis(BasisKind.SAID, words, NOW, "Yes, always.", "Review each time?"),
    )
    assert rig.case(number).based_on == basis

    with store.write() as transaction:
        withdraw_standing(transaction, ruling, "changed my mind", NOW)
        delete_expired_said(transaction, NOW + timedelta(days=CONFIG.said_keep_days))
    assert rig.case(number).based_on == basis


def test_a_number_the_hub_does_not_hold_adds_no_basis(rig: CaseRig) -> None:
    elsewhere = rig.say("entry-elsewhere", conversation="conversation-2")
    number, _ = rig.open_judged()

    assert rig.settle(number, standing=99, said=elsewhere) is CaseSettleOutcome.SETTLED

    (own,) = rig.case(number).based_on
    assert (own.kind, own.number) == (BasisKind.JUDGMENT, None)


@pytest.mark.parametrize("verdict", ["settled", "for_pm", "failed"])
def test_the_switch_turned_off_meanwhile_keeps_nothing_the_judge_said(
    rig: CaseRig, store: Store, verdict: str
) -> None:
    ruling = _standing(store, "Always review first.")
    number, _ = rig.open_judged()
    rig.configure(stand_in_decides=False)

    left = {"needs": "release", "question": "Now?", "recommendation": "Release it."}
    said = left if verdict == "for_pm" else {}

    outcome = rig.settle(number, verdict=verdict, standing=ruling, **said)

    assert outcome is CaseSettleOutcome.FOR_PM
    case = rig.case(number)
    assert case.status.reason is CaseReason.DECISIONS_STOPPED
    assert (case.needs, case.question, case.recommendation) == (None, None, None)
    assert (case.decision, case.detail, case.based_on) == (None, None, ())
    assert case.decision_no is None


@pytest.mark.parametrize("verdict", ["settled", "for_pm", "failed"])
def test_a_judgement_twice_or_past_its_time_is_late(rig: CaseRig, verdict: str) -> None:
    first, _ = rig.open_judged()
    second, _ = rig.open_judged()
    rig.settle(first)
    before = rig.case(first)
    assert rig.settle(first, verdict=verdict, text="Other.") is CaseSettleOutcome.LATE
    assert rig.case(first) == before

    rig.later(JUDGED_FOR)

    assert rig.settle(second, verdict=verdict) is CaseSettleOutcome.LATE
    assert rig.case(second).status.reason is CaseReason.NO_REPLY
    assert rig.case(second).decision is None


def test_another_machine_or_conversation_is_late_and_not_settled(
    rig: CaseRig, store: Store
) -> None:
    judging, _ = rig.open_judged()
    settled, _ = rig.open_judged()
    rig.settle(settled)
    before = rig.case(judging), rig.case(settled)

    other = {"conversation": "conversation-2"}
    assert rig.settle(judging, **other) is CaseSettleOutcome.LATE
    assert rig.decline(settled, **other) is CaseDeclineOutcome.NOT_SETTLED
    with store.write() as transaction:
        machine_with_token(transaction, "beta", "0" * 64, NOW)
        beta = machine_id_by_name(transaction, "beta")
        owner_id = transaction.acting("cases").owner_id
    assert beta is not None
    store.act_as(ActingMachine(beta, owner_id))
    assert rig.settle(judging) is CaseSettleOutcome.LATE
    assert rig.decline(settled) is CaseDeclineOutcome.NOT_SETTLED

    assert (rig.case(judging), rig.case(settled)) == before


# --- declining ---------------------------------------------------------------


def test_a_declined_decision_is_his_and_stays_on_the_case(rig: CaseRig) -> None:
    number, _ = rig.open_judged()
    rig.settle(number)
    rig.later(timedelta(minutes=3))

    assert rig.decline(number) is CaseDeclineOutcome.DECLINED

    case = rig.case(number)
    assert case.status == CaseStatus(
        CaseState.FOR_PM, CaseReason.DECLINED, None, rig.now
    )
    assert (case.decision, case.detail) == (DECISION, "I would rather you decide.")
    assert case.closes_at == rig.now + OPEN_DAYS
    assert rig.decline(number) is CaseDeclineOutcome.NOT_SETTLED


# --- refusals ----------------------------------------------------------------

_LONG = CASE_TEXT_MAX_CHARS + 1
_REQUEST = {"entry_uuid": "e", "text": "t", "cut": False}


@pytest.mark.parametrize(
    "changed",
    [
        {"conversation": MARKER + "/.."},
        {"here": None},
        {"unjudged": "member_unknown"},
        {"unjudged": "declined"},
        {"directory": f"/work\n{MARKER}"},
        {"asked": " \n "},
        {"message": MARKER * (MESSAGE_MAX_CHARS // len(MARKER) + 1)},
        {"requests": [_REQUEST | {"text": MARKER * REQUEST_MAX_CHARS}]},
        {"requests": [_REQUEST | {"entry_uuid": MARKER + "!"}]},
        {"requests": [_REQUEST | {"text": MARKER}] * 4},
        {"seen_entries": [MARKER + "!"]},
        {"seen_entries": ["e"] * (SEEN_ENTRIES_MAX + 1)},
        {"extra": MARKER},
    ],
)
def test_a_refused_opening_quotes_nothing(
    rig: CaseRig, caplog: pytest.LogCaptureFixture, changed: dict[str, Any]
) -> None:
    marked = {
        "asked": MARKER,
        "message": MARKER,
        "requests": [_REQUEST | {"text": MARKER}],
    }

    with caplog.at_level(logging.DEBUG), pytest.raises(StepDocumentError) as error:
        rig.run("case_open", open_document(**(marked | changed)))

    assert MARKER not in str(error.value)
    assert MARKER not in caplog.text
    assert rig.count() == 0


@pytest.mark.parametrize(
    "changed",
    [
        {"text": MARKER * _LONG},
        {"text": ""},
        {"verdict": MARKER},
        {"case": 0},
        {"cost_usd": -1},
        {"seconds": float("nan")},
        {"verdict": "for_pm", "check": None, "needs": MARKER},
        {"verdict": "for_pm", "check": None, "question": " \n "},
        {"verdict": "for_pm", "check": None, "recommendation": MARKER * _LONG},
    ],
)
def test_a_refused_judgement_quotes_nothing(
    rig: CaseRig, changed: dict[str, Any]
) -> None:
    number, _ = rig.open_judged()

    with pytest.raises(StepDocumentError) as error:
        rig.run("case_settle", settle_document(number, text=MARKER) | changed)

    assert MARKER not in str(error.value)


def test_a_refused_decline_quotes_nothing(rig: CaseRig) -> None:
    document = {"case": 1, "conversation": CONVERSATION, "message": MARKER * _LONG}

    with pytest.raises(StepDocumentError) as error:
        rig.run("case_decline", document)

    assert MARKER not in str(error.value)


def test_the_longest_texts_are_accepted(rig: CaseRig) -> None:
    number, _ = rig.open_judged(
        message="m" * MESSAGE_MAX_CHARS,
        requests=[_REQUEST | {"text": "r" * REQUEST_MAX_CHARS}] * 3,
        seen_entries=["e"] * SEEN_ENTRIES_MAX,
        asked="a" * 300,
    )

    assert rig.settle(number, text="d" * CASE_TEXT_MAX_CHARS) is (
        CaseSettleOutcome.SETTLED
    )
    assert len(rig.case(number).opening.asked) == 200
