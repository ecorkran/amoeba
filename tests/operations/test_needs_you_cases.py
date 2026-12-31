"""The cases that wait on the user as entries of ``needs_you`` (slice 324, D1)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.case_support import look_up
from store.question_support import MEMBER_ID, NOW, OTHER_MEMBER_ID

from amoeba.operations.needs_you_models import (
    LookedAtView,
    NeedsYouCase,
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouSession,
    Stalls,
)
from amoeba.operations.status_needs_you import read_scoped_needs
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.programs import remove_member
from amoeba.store.vocabulary import (
    SessionState,
)
from amoeba.wire.times import DOOR_VERSION
from operations.needs_you_rig import (
    ASKED,
    CONVERSATION,
    DIRECTORY,
    SESSION,
    asks,
    entries_in,
    session_says,
    session_waits,
)
from operations.work_support import CONFIG, Rig, open_rig

QUESTION = "Should the page keep the old layout?"
RECOMMENDED = "Use the new layout."
WHY = "The layout is a matter of taste."
#: In the answer of a look-up, and in nothing else.
MARKED = "MARKED-ANSWER"
MINUTE = timedelta(minutes=1)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _the_case(rig: Rig) -> tuple[NeedsYouEntry, NeedsYouCase]:
    (entry,) = entries_in(rig)
    assert entry.kind is NeedsYouKind.CASE and entry.case is not None
    return entry, entry.case


# --- what an entry says ---------------------------------------------------------


def test_a_case_says_what_is_asked_and_what_amoeba_makes_of_it(rig: Rig) -> None:
    found = look_up(1).model_copy(update={"answer": MARKED})
    number = asks(
        rig,
        needs=CaseNeeds.DECISION.value,
        question=QUESTION,
        recommendation=RECOMMENDED,
        decision=WHY,
        look_ups=encode_look_ups((found, look_up(2, known=False))),
    )
    session_waits(rig)

    entry, case = _the_case(rig)

    assert (entry.part, entry.stalls) == (NeedsYouPart.DECIDE, Stalls.SESSION)
    assert (entry.text, entry.since, entry.machine) == (QUESTION, rig.now, "local")
    assert entry.member is not None and entry.member.id == MEMBER_ID
    assert entry.programs == ("demo",)
    assert entry.commands == (
        f"amoeba answer case:{number} --recommended",
        f'amoeba answer case:{number} --text "<your answer>"',
        f"amoeba dismiss case:{number}",
    )
    assert (entry.run_on, entry.run, entry.session) == (None, None, None)
    assert case == NeedsYouCase(
        case=number,
        reason=CaseReason.LEFT_TO_PM,
        not_judged=False,
        why=WHY,
        recommendation=RECOMMENDED,
        can_take=True,
        looked_at=(
            LookedAtView(name=found.name, known=True, fact=found.fact),
            LookedAtView(name=found.name, known=False, fact=""),
        ),
        writing=Writing.WHEN_IT_CHECKS,
        session=NeedsYouSession(
            session_id=SESSION, client="claude-code", directory=DIRECTORY
        ),
    )
    assert MARKED not in entry.model_dump_json()


def test_a_case_from_before_the_judge_said_what_it_needs(rig: Rig) -> None:
    asks(rig, decision=WHY)

    entry, case = _the_case(rig)

    assert (entry.part, entry.text) == (NeedsYouPart.DECIDE, ASKED)
    assert (case.recommendation, case.can_take, case.why) == (None, False, WHY)


def test_a_declined_decision_is_recommended_beside_the_agents_reason(rig: Rig) -> None:
    said = "The tests fail."
    asks(rig, reason=CaseReason.DECLINED.value, decision="Merge it.", detail=said)

    _, case = _the_case(rig)

    assert (case.recommendation, case.why, case.can_take) == ("Merge it.", said, True)


def test_a_recommendation_too_long_to_take_is_still_shown(rig: Rig) -> None:
    long = "x" * 4_000
    asks(rig, needs=CaseNeeds.DECISION.value, recommendation=long)

    entry, case = _the_case(rig)

    assert (case.recommendation, case.can_take) == (long, False)
    assert not any("--recommended" in command for command in entry.commands)


@pytest.mark.parametrize("reason", sorted(NOT_JUDGED_REASONS))
def test_a_case_that_was_not_judged_says_so(rig: Rig, reason: CaseReason) -> None:
    checked = reason is CaseReason.CHECK_FAILED
    decision = "Merge it." if checked else None
    asks(rig, reason=reason.value, detail="it ran out", decision=decision)

    entry, case = _the_case(rig)

    assert entry.part is NeedsYouPart.DECIDE
    assert (case.reason, case.not_judged) == (reason, True)
    assert (case.recommendation, case.why) == (decision, "it ran out")


def test_a_judgement_that_never_came_back_is_listed_since_its_limit(rig: Rig) -> None:
    limit = rig.now
    asks(rig, state=CaseState.JUDGING)
    assert [entry.since for entry in entries_in(rig)] == [limit]

    rig.advance(MINUTE)

    entry, case = _the_case(rig)
    assert (entry.since, case.reason) == (limit, CaseReason.NO_REPLY)


def test_a_case_of_no_member_and_one_of_a_removed_member_are_listed(rig: Rig) -> None:
    asks(rig, "nobody", member_id=None)
    asks(rig, "removed", member_id=OTHER_MEMBER_ID)
    with rig.store.write() as transaction:
        assert remove_member(transaction, OTHER_MEMBER_ID, rig.now)

    nobody, removed = entries_in(rig)

    assert (nobody.member, nobody.programs) == (None, ())
    assert removed.member is not None and removed.member.id == OTHER_MEMBER_ID
    for entry in (nobody, removed):
        assert entry.case is not None and entry.case.writing is Writing.ENDED


@pytest.mark.parametrize(
    ("version", "pushed", "writing"),
    [
        (DOOR_VERSION, True, Writing.TOLD_AT_ONCE),
        (DOOR_VERSION - 1, True, Writing.BEHIND),
    ],
)
def test_a_case_says_how_its_session_is_reached(
    rig: Rig, version: int, pushed: bool, writing: Writing
) -> None:
    asks(rig)
    session_says(
        rig,
        SESSION,
        SessionState.WORKING,
        conversation=CONVERSATION,
        door_version=version,
        push_confirmed_at=NOW if pushed else None,
    )

    entry, case = _the_case(rig)

    # It works on something else, so nothing stands still.
    assert (case.writing, entry.stalls) == (writing, Stalls.NONE)


def test_status_counts_the_cases_of_other_programs(rig: Rig) -> None:
    asks(rig, "mine")
    asks(rig, "theirs", member_id=OTHER_MEMBER_ID)
    asks(rig, "nobody", member_id=None)

    needs = read_scoped_needs(rig.store, CONFIG, rig.now, DOOR_VERSION, [MEMBER_ID])

    members = {entry.member and entry.member.id for entry in needs.entries}
    assert (members, needs.elsewhere) == ({MEMBER_ID, None}, 1)
