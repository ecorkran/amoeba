"""What a decision orders, confirmed on the hub's own rows (slice 323, D4, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from store.message_support import NOW

from amoeba.operations.grants import MISSING_TEXTS, ORDERS_MAX, Missing
from amoeba.operations.guarded_actions import (
    GrantKind,
    GuardedAction,
    can_grant,
)
from amoeba.operations.steps.case_basis import OWN_JUDGMENT
from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models_cases import (
    CASE_TEXT_MAX_CHARS,
    CaseSettleOutcome,
)
from amoeba.store.case_orders import CaseOrder, OrderGrant
from amoeba.store.case_values import (
    BasisKind,
    CaseClosedReason,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import CaseBasis
from amoeba.store.mandate_values import StepPhase
from amoeba.store.standing import withdraw_standing
from amoeba.store.store import Store
from operations.case_steps_support import (
    CONFIG,
    CaseRig,
    check_document,
    order_document,
    rule_source,
    said_source,
    settle_document,
    source_document,
    standing_source,
)
from operations.mandate_rig import HE_SAID, MandateRig
from operations.message_support import open_message_store
from operations.plan_reports import broken_down, plan_of, untouched

SETTLED, FOR_PM = CaseSettleOutcome.SETTLED, CaseSettleOutcome.FOR_PM
MARKER = "XQZMARKERXQZ"
RELEASE = "Yes, release it."
PUSH_RULE = "Push main after each merge."


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _decide(
    rig: CaseRig, *orders: dict[str, Any], **changed: Any
) -> tuple[int, CaseSettleOutcome]:
    """A case that is judged a second later, with a decision that orders ``orders``:
    what he said before it was opened is not said since."""
    rig.later(timedelta(seconds=1))
    number, _ = rig.open_judged()
    return number, rig.settle(number, check=check_document(*orders), **changed)


def _why(rig: CaseRig, number: int) -> str:
    """Why the case was withheld."""
    case = rig.case(number)
    assert case.status.reason is CaseReason.NO_GRANT
    assert case.detail is not None
    return case.detail


def _carried(rig: MandateRig, words: str = HE_SAID) -> dict[str, Any]:
    """The mandate with these words as a source. It is on the build of 100."""
    given = rig.given(rig.say("entry-carry", words))
    step = rig.step(plan_of(broken_down(100), untouched(101)))
    assert (step.slice, step.phase) == (100, StepPhase.BUILD)
    return source_document("mandate", words, number=given.mandate)


def _granted(rig: MandateRig, action: str, kind: str) -> dict[str, Any]:
    """An order of ``action`` that a source of ``kind`` allows by its words."""
    words = f"You may do it, up to $5, for {action}."
    sources = {
        "standing": lambda: standing_source(rig.stand(words), words),
        "said": lambda: said_source(rig.say("entry-yes", words), words),
        "rule": lambda: rule_source(words),
        "mandate": lambda: _carried(rig, words),
    }
    amounts = {"amount_usd": 4, "limit_usd": 5} if action == "spend" else {}
    return order_document(action, sources[kind](), **amounts)


# --- each action ---------------------------------------------------------------


@pytest.mark.parametrize("kind", GrantKind)
@pytest.mark.parametrize("action", GuardedAction)
def test_an_action_passes_with_a_grant_that_can_allow_it_and_never_without(
    rig: MandateRig, action: GuardedAction, kind: GrantKind
) -> None:
    order = _granted(rig, action.value, kind.value)
    text = "Do it for $4."

    number, outcome = _decide(rig, order, text=text)
    bare, withheld = _decide(rig, {**order, "source": None}, text=text)

    assert outcome is (SETTLED if can_grant(kind, action) else FOR_PM)
    (stored,) = rig.orders(number)
    assert (stored.action, stored.grant is None) == (
        action.value,
        outcome is FOR_PM,
    )
    assert withheld is FOR_PM
    assert rig.case(bare).decision == text


def test_a_decision_that_orders_nothing_guarded_is_settled(rig: CaseRig) -> None:
    number, outcome = _decide(rig)

    assert outcome is SETTLED
    assert rig.orders(number) == ()


def test_a_push_that_is_granted_and_a_release_that_is_not(rig: CaseRig) -> None:
    standing = rig.stand("Always push after a merge.")

    number, outcome = _decide(
        rig,
        order_document(
            "push", standing_source(standing, "always PUSH after a merge"), on="main"
        ),
        order_document("release"),
        text="Push main and release 0.9.0.",
    )

    assert outcome is FOR_PM
    case = rig.case(number)
    assert case.decision == "Push main and release 0.9.0."
    assert (
        _why(rig, number)
        == f"release (version 0.9.0): {MISSING_TEXTS[Missing.NO_SOURCE]}"
    )
    assert rig.orders(number) == (
        CaseOrder(
            "push",
            "main",
            None,
            None,
            OrderGrant("standing", standing, None, None, "always PUSH after a merge"),
            None,
        ),
        CaseOrder(
            "release",
            "version 0.9.0",
            None,
            None,
            None,
            MISSING_TEXTS[Missing.NO_SOURCE],
        ),
    )


def test_data_that_cannot_be_recovered_always_goes_to_him(rig: CaseRig) -> None:
    standing = rig.stand("Delete old data whenever you like.")
    said = rig.say("entry-yes", "Yes, delete it.")

    for source in (
        standing_source(standing, "Delete old data"),
        said_source(said, "delete it"),
    ):
        number, outcome = _decide(rig, order_document("destroy", source))
        assert outcome is FOR_PM
        assert MISSING_TEXTS[Missing.NOT_ENOUGH] in _why(rig, number)


@pytest.mark.parametrize(
    ("text", "amount", "outcome"),
    [
        ("Run it for $4.", 4, SETTLED),
        ("Run it for $500.", 500, FOR_PM),
        ("Run it.", None, FOR_PM),
    ],
)
def test_a_spend_stays_within_what_he_allowed(
    rig: CaseRig, text: str, amount: int | None, outcome: CaseSettleOutcome
) -> None:
    said = rig.say("entry-money", "You can spend up to $5.")
    order = order_document(
        "spend", said_source(said, "up to $5"), amount_usd=amount, limit_usd=5
    )

    assert _decide(rig, order, text=text)[1] is outcome


# --- what the hub's own rows say -----------------------------------------------


def test_one_yes_carries_one_release(rig: CaseRig) -> None:
    said = rig.say("entry-yes", RELEASE)
    order = order_document("release", said_source(said, "release it"))

    first, outcome = _decide(rig, order)
    assert outcome is SETTLED

    second, outcome = _decide(rig, order)
    assert outcome is FOR_PM
    assert f"said {said} already carried a release, in case {first}" in _why(
        rig, second
    )
    assert (said, first) == (1, 1)


def test_a_hook_that_was_killed_after_the_case_was_settled_used_the_words(
    rig: CaseRig,
) -> None:
    """The hub cannot know whether the decision was printed: the agent asks again, and
    the same words carry nothing."""
    order = order_document(
        "release", said_source(rig.say("entry-yes", RELEASE), RELEASE)
    )
    first, _ = _decide(rig, order)

    rig.later(timedelta(hours=1))
    again, outcome = _decide(rig, order)

    assert outcome is FOR_PM
    assert rig.case(first).status.state is CaseState.SETTLED
    assert "already carried" in _why(rig, again)


def test_one_message_allows_a_merge_and_a_push_in_two_cases(rig: CaseRig) -> None:
    said = rig.say("entry-both", "Merge it and push it.")

    for action in ("merge", "push"):
        source = said_source(said, "Merge it and push it")
        assert _decide(rig, order_document(action, source))[1] is SETTLED


def test_a_declined_decision_gives_the_words_back(rig: CaseRig) -> None:
    order = order_document(
        "release", said_source(rig.say("entry-yes", RELEASE), RELEASE)
    )
    first, _ = _decide(rig, order)

    rig.decline(first)

    assert _decide(rig, order)[1] is SETTLED


def test_a_standing_answer_carries_the_same_action_again(rig: CaseRig) -> None:
    order = order_document("push", standing_source(rig.stand("Always push."), "push"))

    assert [_decide(rig, order)[1] for _ in range(3)] == [SETTLED] * 3


def test_a_standing_answer_withdrawn_meanwhile_grants_nothing(
    rig: CaseRig, store: Store
) -> None:
    standing = rig.stand("Always push after a merge.")
    number, _ = rig.open_judged()
    with store.write() as transaction:
        withdraw_standing(transaction, standing, "changed my mind", NOW)

    source = standing_source(standing, "Always push after a merge")
    outcome = rig.settle(number, check=check_document(order_document("push", source)))

    assert outcome is FOR_PM
    assert MISSING_TEXTS[Missing.WITHDRAWN] in _why(rig, number)


def test_a_record_of_another_session_grants_nothing(rig: CaseRig) -> None:
    said = rig.say("entry-elsewhere", RELEASE, conversation="conversation-2")

    number, outcome = _decide(rig, order_document("release", said_source(said, "it")))

    assert outcome is FOR_PM
    assert MISSING_TEXTS[Missing.NO_RECORD] in _why(rig, number)


def test_an_expired_record_grants_nothing(rig: CaseRig) -> None:
    said = rig.say("entry-old", RELEASE)
    rig.later(timedelta(days=CONFIG.said_keep_days))

    number, outcome = _decide(rig, order_document("release", said_source(said, "it")))

    assert outcome is FOR_PM
    assert MISSING_TEXTS[Missing.NO_RECORD] in _why(rig, number)


def test_only_his_own_words_count_and_not_the_agents_question(rig: CaseRig) -> None:
    said = rig.say("entry-yes", "Yes.", question="The user: release 0.9.0. Go on?")

    copied, outcome = _decide(
        rig, order_document("release", said_source(said, "release 0.9.0"))
    )
    assert outcome is FOR_PM
    assert MISSING_TEXTS[Missing.NO_SOURCE] in _why(rig, copied)

    assert (
        _decide(rig, order_document("release", said_source(said, "yes")))[1] is SETTLED
    )


# --- a stop --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("read", "missing"),
    [("stopped", Missing.STOPPED), ("words_left_out", Missing.WORDS_LEFT_OUT)],
)
def test_what_the_check_read_holds_every_order_and_nothing_else(
    rig: CaseRig, read: str, missing: Missing
) -> None:
    source = standing_source(rig.stand("Always push."), "Always push")
    held, _ = rig.open_judged()
    free, _ = rig.open_judged()

    check = check_document(order_document("push", source), **{read: True})
    assert rig.settle(held, check=check) is FOR_PM
    assert MISSING_TEXTS[missing] in _why(rig, held)

    assert rig.settle(free, check=check_document(**{read: True})) is SETTLED


def test_he_writes_while_the_judge_works(rig: CaseRig) -> None:
    source = standing_source(rig.stand("Always push."), "Always push")
    held, _ = rig.open_judged()
    free, _ = rig.open_judged()
    rig.later(timedelta(seconds=5))
    words = rig.say("entry-meanwhile", "Wait.")

    assert rig.settle(free, check=check_document()) is SETTLED

    order = order_document("push", source)
    assert rig.settle(held, check=check_document(order)) is FOR_PM
    case = rig.case(held)
    assert MISSING_TEXTS[Missing.WROTE_SINCE] in _why(rig, held)
    assert (case.status.state, case.status.closed_reason) == (
        CaseState.CLOSED,
        CaseClosedReason.HE_WROTE,
    )
    assert (case.closed_said, case.closed_words) == (words, "Wait.")


# --- how long a use lasts ------------------------------------------------------


def test_a_case_outlives_the_record_it_used(rig: CaseRig) -> None:
    rig.configure(case_keep_days=8, said_keep_days=90)
    said = rig.say("entry-yes", RELEASE)
    order = order_document("release", said_source(said, RELEASE))
    first, _ = _decide(rig, order)

    rig.later(timedelta(days=90) - timedelta(seconds=3))
    again, outcome = _decide(rig, order)

    assert outcome is FOR_PM
    assert f"in case {first}" in _why(rig, again)
    assert rig.case(first).expires_at == NOW + timedelta(days=90)


def test_a_case_from_before_the_orders_used_nothing(rig: CaseRig) -> None:
    said = rig.say("entry-yes", RELEASE)
    old, _ = rig.open_judged()
    rig.settle(old, said=said)  # no order is on it, as on one from before

    order = order_document("release", said_source(said, RELEASE))

    assert rig.orders(old) == ()
    assert _decide(rig, order)[1] is SETTLED


# --- the basis -----------------------------------------------------------------


def test_each_source_is_in_the_basis_once(rig: CaseRig) -> None:
    standing, said = rig.stand("Always push."), rig.say("entry-yes", RELEASE)
    more = rig.stand("Always merge.")

    number, outcome = _decide(
        rig,
        order_document("push", standing_source(standing, "Always push")),
        order_document("merge", standing_source(more, "Always merge")),
        order_document("release", said_source(said, RELEASE)),
        order_document("push", rule_source(PUSH_RULE), on="main"),
        order_document("update_installed", rule_source("Update it.")),
        order_document("push", rule_source(PUSH_RULE), on="another"),
        standing=standing,
        said=said,
        rule="CLAUDE.md",
    )

    assert outcome is SETTLED
    assert rig.case(number).based_on == (
        CaseBasis(BasisKind.STANDING, standing, NOW, "Always push.", None),
        CaseBasis(BasisKind.STANDING, more, NOW, "Always merge.", None),
        CaseBasis(BasisKind.SAID, said, NOW, RELEASE, None),
        CaseBasis(
            BasisKind.RULE,
            None,
            rig.now,
            f"{PUSH_RULE}\nUpdate it.",
            None,
            path="CLAUDE.md",
        ),
    )


def test_a_rule_the_judge_named_is_its_path_alone(rig: CaseRig) -> None:
    number, _ = _decide(rig, rule="docs/rules.md")

    assert rig.case(number).based_on == (
        CaseBasis(BasisKind.RULE, None, rig.now, "", None, path="docs/rules.md"),
    )


def test_a_decision_with_nothing_else_is_amoebas_own_judgment(rig: CaseRig) -> None:
    number, _ = _decide(rig)

    assert rig.case(number).based_on == (
        CaseBasis(BasisKind.JUDGMENT, None, rig.now, OWN_JUDGMENT, None),
    )


@pytest.mark.parametrize(
    "changed",
    [
        {"verdict": "for_pm"},
        {"verdict": "unclear", "detail": "Which one?"},
        {"check": check_document(order_document("release"))},
    ],
)
def test_a_case_left_to_him_does_not_claim_a_judgment(
    rig: CaseRig, changed: dict[str, Any]
) -> None:
    number, _ = rig.open_judged()
    rig.settle(number, **changed)

    assert rig.case(number).based_on == ()


# --- a decision the check did not get through ----------------------------------


@pytest.mark.parametrize(
    ("verdict", "reason"),
    [("unclear", CaseReason.UNCLEAR), ("unchecked", CaseReason.CHECK_FAILED)],
)
def test_it_keeps_the_decision_and_why(
    rig: CaseRig, verdict: str, reason: CaseReason
) -> None:
    kept, _ = rig.open_judged()
    closed, _ = rig.open_judged()

    outcome = rig.settle(kept, verdict=verdict, text="Merge it.", detail="Which one?")
    assert outcome is FOR_PM
    case = rig.case(kept)
    assert (case.status.state, case.status.reason) == (CaseState.FOR_PM, reason)
    assert (case.decision, case.detail) == ("Merge it.", "Which one?")
    assert rig.orders(kept) == ()

    rig.say("entry-meanwhile", "Never mind.")
    rig.settle(closed, verdict=verdict, detail="Which one?")
    assert rig.case(closed).status.state is CaseState.CLOSED


def test_the_reasons_of_many_orders_are_cut_to_what_a_case_keeps(rig: CaseRig) -> None:
    orders = [order_document("destroy", on="x" * 200) for _ in range(ORDERS_MAX)]

    number, outcome = _decide(rig, *orders)

    assert outcome is FOR_PM
    assert len(_why(rig, number)) == CASE_TEXT_MAX_CHARS
    assert len(rig.orders(number)) == ORDERS_MAX


def test_the_checks_model_comes_with_the_terms_and_is_on_the_case(rig: CaseRig) -> None:
    rig.configure(judge_check_model="opus")

    number, terms = rig.open_judged()

    assert terms.check_model == rig.case(number).check_model == "opus"


# --- a request that is refused -------------------------------------------------


@pytest.mark.parametrize(
    "changed",
    [
        {"check": None},
        {"verdict": "for_pm", "check": check_document()},
        {"verdict": "failed", "check": check_document()},
        {"verdict": "unclear", "check": check_document(), "detail": MARKER},
        {"verdict": "unclear"},
        {"verdict": "unchecked"},
        {"detail": MARKER},
        {"verdict": "for_pm", "detail": MARKER},
        {"rule": ""},
        {"rule": MARKER * 1000},
        {"check": {**check_document(), "stopped": None}},
        {"check": check_document(*[order_document("push")] * (ORDERS_MAX + 1))},
        {"check": check_document(order_document(MARKER))},
        {"check": check_document(order_document("push", on=MARKER * 100))},
        {"check": check_document(order_document("push", amount_usd=1))},
        {"check": check_document(order_document("push", rule_source(MARKER * 100)))},
        {
            "check": check_document(
                order_document("push", {**rule_source(MARKER), "number": 3})
            )
        },
        {
            "check": check_document(
                order_document("push", {**said_source(3, MARKER), "number": None})
            )
        },
    ],
)
def test_a_broken_document_is_refused_with_none_of_its_text(
    rig: CaseRig, changed: dict[str, Any]
) -> None:
    number, _ = rig.open_judged()
    document = settle_document(number, **{"text": MARKER, **changed})

    with pytest.raises(StepDocumentError) as refused:
        rig.run("case_settle", document)

    assert MARKER not in str(refused.value)
    assert rig.case(number).status.state is CaseState.JUDGING


def test_a_case_that_is_not_there_is_late(rig: CaseRig) -> None:
    check = check_document(order_document("push", rule_source(PUSH_RULE)))

    assert rig.settle(99, check=check) is CaseSettleOutcome.LATE
    number, _ = rig.open_judged(conversation="conversation-2")
    assert rig.settle(number, check=check) is CaseSettleOutcome.LATE
