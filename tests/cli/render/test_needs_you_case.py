"""A case in the text of ``needs-you`` and ``status`` (slice 324, UI Specifications)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from amoeba.cli.render.needs_you import CUT_NOTE, needs_you_lines
from amoeba.look_ups.models import LookUpName
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.needs_you_models import (
    LookedAtView,
    NeedsYouCase,
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouSession,
    Stalls,
)
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_values import CaseReason

NOW = datetime(2026, 12, 30, 9, 30, tzinfo=UTC)
QUESTION = "Should the review page keep the old layout?"
CASE = NeedsYouCase(
    case=12,
    reason=CaseReason.LEFT_TO_PM,
    not_judged=False,
    why="The layout is a matter of taste.",
    recommendation="Use the new layout and delete the old.",
    can_take=True,
    looked_at=(
        LookedAtView(
            name=LookUpName.GIT_HISTORY, known=True, fact="3 commits since v0.26.8"
        ),
        LookedAtView(name=LookUpName.CI_RUNS, known=False, fact=""),
    ),
    writing=Writing.TOLD_AT_ONCE,
    session=NeedsYouSession(
        session_id="a" * 32, client="claude-code", directory="/work/squadron"
    ),
)
COMMANDS = (
    "amoeba answer case:12 --recommended",
    'amoeba answer case:12 --text "<your answer>"',
    "amoeba dismiss case:12",
)


SHOWN_COMMANDS = [
    "    run on any machine:",
    *(f"      {command}" for command in COMMANDS),
]


def _entry(
    case: NeedsYouCase | None = CASE,
    *,
    part: NeedsYouPart = NeedsYouPart.DECIDE,
    stalls: Stalls = Stalls.SESSION,
    text: str = QUESTION,
) -> NeedsYouEntry:
    return NeedsYouEntry(
        kind=NeedsYouKind.CASE,
        part=part,
        stalls=stalls,
        since=NOW - timedelta(minutes=12),
        member=MemberName(id="squadron", name="squadron"),
        programs=("demo",),
        machine="macbook",
        text=text,
        commands=COMMANDS,
        run_on=None,
        case=case,
    )


def _lines(*entries: NeedsYouEntry) -> list[str]:
    return needs_you_lines(entries, (), NOW)


def test_a_case_says_what_is_recommended_and_why_it_is_his() -> None:
    assert _lines(_entry()) == [
        "Needs you: every program",
        "You decide",
        "  question · squadron · on macbook · 12m · case 12",
        "    Should the review page keep the old layout?",
        "    recommends: Use the new layout and delete the old.",
        "    why it is yours: The layout is a matter of taste.",
        "    looked at: git_history: 3 commits since v0.26.8; ci_runs told nothing",
        "    stalled: that session waits",
        *SHOWN_COMMANDS,
    ]


def test_a_case_with_no_session_and_nothing_known_leaves_those_lines_out() -> None:
    bare = CASE.model_copy(
        update={
            "why": None,
            "recommendation": None,
            "looked_at": (),
            "session": None,
        }
    )

    assert _lines(_entry(bare, stalls=Stalls.NONE))[2:] == [
        "  question · squadron · on macbook · 12m · case 12",
        "    Should the review page keep the old layout?",
        "    why it is yours: Amoeba left it to you",
        *SHOWN_COMMANDS,
    ]


@pytest.mark.parametrize(
    ("reason", "expected"),
    [
        (CaseReason.DECLINED, "the agent did not act on the decision: no time"),
        (CaseReason.MODEL_FAILED, "not judged: the model call failed: no time"),
    ],
)
def test_any_other_reason_is_named_before_what_is_known_of_it(
    reason: CaseReason, expected: str
) -> None:
    case = CASE.model_copy(update={"reason": reason, "why": "no time"})

    assert f"    why it is yours: {expected}" in _lines(_entry(case))


def test_each_part_that_has_an_entry_has_its_heading_once() -> None:
    lines = _lines(
        _entry(),
        _entry(),
        _entry(part=NeedsYouPart.RELEASE),
        _entry(part=NeedsYouPart.NO_QUESTION),
    )

    assert [line for line in lines[1:] if not line.startswith(" ")] == [
        "You decide",
        "Ready to release",
        "Waiting, with nothing asked",
    ]


def test_markup_and_control_characters_are_shown_as_text() -> None:
    marked = "<b>now</b>\x1b[2J"
    shown = "<b>now</b>\\x1b[2J"
    case = CASE.model_copy(
        update={
            "why": marked,
            "recommendation": marked,
            "looked_at": (
                LookedAtView(name=LookUpName.ISSUE, known=True, fact=marked),
            ),
        }
    )

    text = "\n".join(_lines(_entry(case, text=marked)))

    assert "\x1b" not in text
    assert text.count(shown) == 4


def test_a_long_recommendation_is_cut_and_says_where_it_is_whole() -> None:
    case = CASE.model_copy(update={"recommendation": "long " * 60})

    lines = _lines(_entry(case))

    assert any(line.startswith("    recommends: ") and "…" in line for line in lines)
    assert f"  {CUT_NOTE}" in lines
