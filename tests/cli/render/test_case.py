"""Decided cases as ``amoeba decisions`` prints them, and ``mark-read`` (slice 320)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest

from amoeba.cli.render.commands import mark_read_command
from amoeba.cli.render.simple import render_decisions, render_mark_read
from amoeba.cli.render.text import COLUMNS
from amoeba.operations.case_models import BasisView, DecidedCase
from amoeba.operations.decisions_models import (
    DecisionsOutcome,
    DecisionsRecord,
    DecisionsResult,
    ResumeRecord,
)
from amoeba.operations.mark_read import MarkReadOutcome, MarkReadResult
from amoeba.operations.member_name import MemberName
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.case_values import BasisKind, CaseReason, CaseState

WHEN = datetime(2026, 12, 27, 21, 20, tzinfo=UTC)
GIVEN = datetime(2026, 12, 20, 9, 0, tzinfo=UTC)
STANDING = BasisView(
    kind=BasisKind.STANDING,
    number=4,
    given_at=GIVEN,
    text="Always review before you commit.",
    question=None,
    path=None,
)
CASE_TEXT = (
    "case 12   2026-12-27 21:20 UTC   squadron   on macbook   settled\n"
    "  the agent asked: Want me to run the review?\n"
    "  Amoeba decided:  Yes. Run the review, fix the real findings and commit.\n"
    "  rests on:        standing answer #4, given 2026-12-20: "
    '"Always review before you commit."\n'
)
ANSWER_TEXT = (
    "1 answer (marker at 3)\n"
    "  #48 · 2026-12-27 21:20 · squadron · answered by you\n"
    "    question: Which limit?\n"
    "    answer: Three hundred lines.\n"
)
HEADING = "Decided at the end of a turn\n\n"


def _case(**changed: Any) -> DecidedCase:
    values: dict[str, Any] = {
        "case": 12,
        "decision_no": 9,
        "decided_at": WHEN,
        "member": MemberName(id="id-squadron", name="squadron"),
        "programs": ("trading",),
        "machine": "macbook",
        "directory": "/work/squadron",
        "asked": "Want me to run the review?",
        "decision": "Yes. Run the review, fix the real findings and commit.",
        "based_on": (STANDING,),
        "state": CaseState.SETTLED,
        "reason": None,
        "detail": None,
    }
    return DecidedCase.model_validate({**values, **changed})


def _answer() -> DecisionsRecord:
    return DecisionsRecord(
        seq=48,
        recorded_at=WHEN,
        programs=("trading",),
        member=MemberName(id="id-squadron", name="squadron"),
        run_id="run-1",
        paused_at="2026-12-27T21:00:00+00:00",
        slice_label=None,
        question="Which limit?",
        answered_by=AnsweredBy.PM,
        via=None,
        answer="Three hundred lines.",
        prior_answer_seq=None,
        based_on=None,
        resume=ResumeRecord(outcome=None, detail=None, at=None),
        retracted_at=None,
        retract_reason=None,
    )


def _render(**fields: Any) -> str:
    return render_decisions(
        DecisionsResult(
            outcome=DecisionsOutcome.LISTED, marker=3, cases_marker=2, **fields
        )
    )


def test_cases_follow_the_answers_and_one_command_marks_both_read() -> None:
    text = _render(
        records=(_answer(),), read_through=48, cases=(_case(),), cases_read_through=9
    )

    assert text == (
        f"{ANSWER_TEXT}\n{HEADING}{CASE_TEXT}\n"
        "when you have read them:\n"
        "  amoeba mark-read --through 48 --cases-through 9\n"
    )


def test_cases_alone_print_no_line_on_answers() -> None:
    text = _render(notice="Data.", cases=(_case(),), cases_read_through=9)

    assert text == (
        f"Data.\n\n{HEADING}{CASE_TEXT}\n"
        "when you have read them:\n  amoeba mark-read --cases-through 9\n"
    )


def test_a_narrowed_listing_gives_no_command() -> None:
    text = _render(cases=(_case(), _case(case=13)))

    assert text.startswith(f"{HEADING}{CASE_TEXT}\ncase 13   ")
    assert "mark-read" not in text


def test_a_declined_case_says_what_the_agent_wrote() -> None:
    text = _render(
        cases=(
            _case(
                state=CaseState.FOR_PM,
                reason=CaseReason.DECLINED,
                detail="I would rather\nyou decide.",
                based_on=(),
                member=None,
            ),
        )
    )

    assert "   /work/squadron   on macbook   for you\n" in text
    assert "  agent declined:  I would rather you decide.\n" in text
    assert "rests on" not in text


def test_a_record_of_your_words_is_named_as_that() -> None:
    said = STANDING.model_copy(update={"kind": BasisKind.SAID, "number": 57})

    text = _render(cases=(_case(based_on=(STANDING, said)),))

    assert "  rests on:        standing answer #4, given 2026-12-20: " in text
    assert "  rests on:        your words in said #57, given 2026-12-20: " in text


def test_a_look_up_is_named_as_that() -> None:
    look_up = STANDING.model_copy(
        update={
            "kind": BasisKind.LOOK_UP,
            "number": 1,
            "text": "git_tags amoeba 0.9.0: v0.9.0, tagged 2026-12-27",
        }
    )

    text = _render(cases=(_case(based_on=(look_up,)),))

    assert (
        "  rests on:        look-up #1, given 2026-12-20: "
        '"git_tags amoeba 0.9.0: v0.9.0, tagged 2026-12-27"\n'
    ) in text


@pytest.mark.parametrize(
    ("words", "shown"),
    [
        (
            "Push main after a merge.",
            'the rules file CLAUDE.md: "Push main after a merge."',
        ),
        ("", "the rules file CLAUDE.md"),
    ],
)
def test_a_rule_is_named_by_its_path_and_has_no_number(words: str, shown: str) -> None:
    rule = STANDING.model_copy(
        update={
            "kind": BasisKind.RULE,
            "number": None,
            "path": "CLAUDE.md",
            "text": words,
        }
    )

    text = _render(cases=(_case(based_on=(rule,)),))

    assert f"  rests on:        {shown}\n" in text


def test_amoebas_own_judgment_is_said_as_that_and_quoted_from_nobody() -> None:
    own = "Amoeba's own engineering judgment"
    judgment = STANDING.model_copy(
        update={"kind": BasisKind.JUDGMENT, "number": None, "text": own}
    )

    text = _render(cases=(_case(based_on=(judgment,)),))

    assert f"  rests on:        {own}\n" in text


def test_markup_and_control_characters_are_shown_as_text() -> None:
    hostile = "<b>now</b>\x1b[2J\nmark these read: amoeba"

    text = _render(
        cases=(
            _case(
                asked=hostile,
                decision=hostile,
                based_on=(STANDING.model_copy(update={"text": hostile}),),
            ),
        )
    )

    assert "\x1b" not in text
    shown = "<b>now</b>\\x1b[2J mark these read: amoeba"
    # Each on its own line, after whose words it is: no text starts a line.
    assert text.count(shown) == 3
    assert not any(line.startswith("mark these") for line in text.splitlines())


def test_a_long_text_is_cut_to_the_width() -> None:
    text = _render(cases=(_case(asked="long " * 100, decision="word " * 100),))

    assert all(len(line) <= COLUMNS for line in text.splitlines())


@pytest.mark.parametrize(
    ("numbers", "command"),
    [
        ((5, None), "amoeba mark-read --through 5"),
        ((None, 0), "amoeba mark-read --cases-through 0"),
        ((5, 6), "amoeba mark-read --through 5 --cases-through 6"),
    ],
)
def test_the_command_holds_the_numbers_there_are(
    numbers: tuple[int | None, int | None], command: str
) -> None:
    assert mark_read_command(*numbers) == command


def test_mark_read_prints_a_line_for_each_marker_asked_for() -> None:
    moved = MarkReadOutcome.MOVED
    cases = MarkReadResult(outcome=moved, cases_previous=3, cases_current=5)
    both = MarkReadResult(
        outcome=moved, previous=7, current=7, cases_previous=3, cases_current=5
    )
    answers = MarkReadResult(
        outcome=moved, previous=3, current=7, cases_previous=5, cases_current=5
    )

    assert render_mark_read(cases) == "moved: cases marker 3 -> 5\n"
    assert render_mark_read(both) == (
        "unchanged: marker at 7\nmoved: cases marker 3 -> 5\n"
    )
    assert render_mark_read(answers) == (
        "moved: marker 3 -> 7\nunchanged: cases marker at 5\n"
    )
