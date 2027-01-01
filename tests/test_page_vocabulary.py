"""The page's copies of the hub's values and words are the hub's.

The page is TypeScript and cannot import them, so its source is read as text here."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path
from typing import Any

import pytest
from pydantic import TypeAdapter, ValidationError

from amoeba.cli.render import case as case_text
from amoeba.cli.render import mandates as mandates_text
from amoeba.cli.render import needs_you as needs_you_text
from amoeba.cli.render.activity import DECIDED_WORDS, event_text
from amoeba.cli.render.session import QUESTION_WORDS
from amoeba.operations.activity_models import ActivityOutcome, ActivityRejection
from amoeba.operations.answer import AnswerOutcome
from amoeba.operations.answer_case import CLOSED_WORDS
from amoeba.operations.dismiss import DismissOutcome
from amoeba.operations.mandate_models import CarryStopOutcome
from amoeba.operations.mandate_parts import STOPS_MAX, MandateParts, PlanNumber
from amoeba.operations.mandate_texts import page_sentence, parts_words
from amoeba.operations.mark_read import MarkReadOutcome
from amoeba.operations.message_models import MAX_BODY_LENGTH
from amoeba.operations.needs_you_models import (
    NeedsYouKind,
    NeedsYouOutcome,
    NeedsYouPart,
    Stalls,
    WaitingWorkKind,
)
from amoeba.operations.page_mandate_models import GiveMandateOutcome
from amoeba.operations.session_models import (
    SessionOutcome,
    SessionRejection,
)
from amoeba.operations.user_message_models import (
    CancelMessageOutcome,
    WriteToSessionOutcome,
    WriteToSessionRejection,
    Writing,
)
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    BasisKind,
    CaseClosedReason,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.mandate_values import StepPhase, StepState, WorkOrder
from amoeba.store.vocabulary import (
    KIND_OF_EVENT,
    ActivityEvent,
    ActivityKind,
    ClosedReason,
    Door,
    QuestionState,
    ReportSource,
    ResumeOutcome,
    SaidSource,
    SessionState,
    UserMessageState,
)

PAGE_SOURCE = Path(__file__).parent.parent / "page" / "src"
CONSTANTS = PAGE_SOURCE / "data" / "constants.ts"
NEEDS_YOU_WORDS = PAGE_SOURCE / "needs-you" / "words.ts"
EVENTS = PAGE_SOURCE / "activity" / "events.ts"
CASE_WORDS = PAGE_SOURCE / "activity" / "case-words.ts"
MANDATE_WORDS = PAGE_SOURCE / "mandates" / "words.ts"
#: Each holds the page and the hub to the same words.
SENTENCES = PAGE_SOURCE / "mandates" / "sentences.json"
CHECKOUT_PART = PAGE_SOURCE / "session" / "ThisCheckout.tsx"


def _object_body(path: Path, name: str) -> str:
    """What is between the braces of the object ``name`` is set to."""
    source = path.read_text(encoding="utf-8")
    found = re.search(rf"\bconst {name}\b[^=]*=\s*\{{(.*?)\}}", source, re.S)
    assert found is not None, f"{path.name} has no object {name}"
    return found.group(1)


def _page_enum(name: str) -> dict[str, str]:
    """The page's constant ``name``: each member's name and its value."""
    return dict(re.findall(r'(\w+)\s*:\s*"([^"]*)"', _object_body(CONSTANTS, name)))


@pytest.mark.parametrize(
    "enum",
    [
        SessionState,
        ReportSource,
        SaidSource,
        SessionOutcome,
        QuestionState,
        AnsweredBy,
        NeedsYouOutcome,
        NeedsYouKind,
        NeedsYouPart,
        Stalls,
        WaitingWorkKind,
        AnswerOutcome,
        ResumeOutcome,
        DismissOutcome,
        ActivityOutcome,
        ActivityKind,
        ActivityEvent,
        MarkReadOutcome,
        UserMessageState,
        Writing,
        WriteToSessionOutcome,
        CancelMessageOutcome,
        CaseState,
        CaseReason,
        CaseNeeds,
        CaseClosedReason,
        BasisKind,
        Door,
        CarryStopOutcome,
        GiveMandateOutcome,
        WorkOrder,
        StepPhase,
        StepState,
    ],
)
def test_the_page_has_every_value_the_hub_sends(enum: type[StrEnum]) -> None:
    assert set(_page_enum(enum.__name__).values()) == {member.value for member in enum}


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("NO_SUCH_SESSION", SessionRejection.NO_SUCH_SESSION),
        ("NO_SUCH_RECORD", ActivityRejection.NO_SUCH_RECORD),
        ("DISMISSED", ClosedReason.DISMISSED),
        ("MALFORMED", WriteToSessionRejection.MALFORMED),
    ],
)
def test_the_page_has_the_values_it_tells_apart(name: str, value: StrEnum) -> None:
    source = CONSTANTS.read_text(encoding="utf-8")
    found = re.search(rf'\bconst {name}\s*=\s*"([^"]*)"', source)
    assert found is not None
    assert found.group(1) == value.value


def test_the_page_counts_to_the_hubs_limit_of_a_text() -> None:
    source = CONSTANTS.read_text(encoding="utf-8")
    found = re.search(r"\bconst MESSAGE_MAX_CHARS\s*=\s*(\d+);", source)
    assert found is not None
    assert int(found.group(1)) == MAX_BODY_LENGTH


def test_the_page_says_each_event_and_whose_its_texts_are_as_the_cli_does() -> None:
    events, kinds = _page_enum("ActivityEvent"), _page_enum("ActivityKind")
    rows = re.findall(
        r"\[ActivityEvent\.(\w+)\]: \{ kind: ActivityKind\.(\w+), "
        r'words: "([^"]*)", text: (\w+), about: (\w+) \}',
        EVENTS.read_text(encoding="utf-8"),
    )
    # The page's names of the speakers are the CLI's, but for their case.
    assert {
        events[event]: (kinds[kind], words, text.upper(), about.upper())
        for event, kind, words, text, about in rows
    } == {
        event.value: (
            KIND_OF_EVENT[event].value,
            told.words,
            "NULL" if told.text is None else told.text.name,
            "NULL" if told.about is None else told.about.name,
        )
        for event in ActivityEvent
        for told in (event_text(event),)
    }


@pytest.mark.parametrize(
    ("path", "name", "words"),
    [
        (CHECKOUT_PART, "QUESTION_WORDS", QUESTION_WORDS),
        (NEEDS_YOU_WORDS, "PART_WORDS", needs_you_text.PART_WORDS),
        (NEEDS_YOU_WORDS, "KIND_WORDS", needs_you_text.KIND_WORDS),
        (NEEDS_YOU_WORDS, "WORK_WORDS", needs_you_text.WORK_WORDS),
        (CASE_WORDS, "STATE_WORDS", case_text.STATE_WORDS),
        (CASE_WORDS, "REASON_WORDS", case_text.REASON_WORDS),
        (CASE_WORDS, "CLOSED_WORDS", CLOSED_WORDS),
        (CASE_WORDS, "ANSWERED_WORDS", case_text.ANSWERED_WORDS),
        (MANDATE_WORDS, "STEP_WORDS", mandates_text.STEP_WORDS),
    ],
)
def test_the_page_says_each_value_in_the_clis_words(
    path: Path, name: str, words: Mapping[StrEnum, str]
) -> None:
    said = re.findall(r'\[(\w+)\.(\w+)\]\s*:\s*"([^"]*)"', _object_body(path, name))
    assert {_page_enum(enum)[member]: word for enum, member, word in said} == {
        value.value: word for value, word in words.items()
    }


@pytest.mark.parametrize(
    "name", ["NOTHING_CARRIED", "DECISIONS_OFF", "NOT_RUNNING", "NO_STEP"]
)
def test_the_page_says_of_a_mandate_what_the_cli_does(name: str) -> None:
    source = MANDATE_WORDS.read_text(encoding="utf-8")
    found = re.search(rf'\bconst {name}\s*=\s*"([^"]*)"', source)
    assert found is not None
    assert found.group(1) == getattr(mandates_text, name)


@pytest.mark.parametrize(
    "case",
    json.loads(SENTENCES.read_text(encoding="utf-8")),
    ids=lambda case: case["sentence"],
)
def test_the_hub_makes_the_sentence_that_the_page_shows(case: dict[str, Any]) -> None:
    parts = MandateParts.model_validate(case["parts"])

    assert page_sentence(parts) == case["sentence"]
    assert parts_words(parts) == case["line"]


def test_the_page_takes_the_numbers_that_the_hub_takes() -> None:
    source = CONSTANTS.read_text(encoding="utf-8")
    limits = dict(re.findall(r"\bconst (\w+_MAX)\s*=\s*(\d+);", source))
    highest = int(limits["PLAN_NUMBER_MAX"])

    numbers = TypeAdapter[int](PlanNumber)
    assert numbers.validate_python(highest) == highest
    with pytest.raises(ValidationError):
        numbers.validate_python(highest + 1)
    assert int(limits["STOPS_MAX"]) == STOPS_MAX


@pytest.mark.parametrize(
    "name",
    ["NO_MEMBER", "NO_MACHINE", "NO_AGE", "NO_STOP_REASON", "NO_SESSION_LINE"],
)
def test_the_page_says_what_an_entry_lacks_in_the_clis_words(name: str) -> None:
    source = NEEDS_YOU_WORDS.read_text(encoding="utf-8")
    found = re.search(rf'\bconst {name}\s*=\s*"([^"]*)"', source)
    assert found is not None
    assert found.group(1) == getattr(needs_you_text, name)


def test_the_page_says_a_decided_case_and_one_not_judged_as_the_cli_does() -> None:
    source = CASE_WORDS.read_text(encoding="utf-8")
    judged = re.search(r"\bconst JUDGED_REASONS\b[^=]*=\s*\[(.*?)\]", source, re.S)
    assert judged is not None
    reasons = _page_enum("CaseReason")
    assert {
        reasons[name] for name in re.findall(r"CaseReason\.(\w+)", judged.group(1))
    } == {reason.value for reason in set(CaseReason) - NOT_JUDGED_REASONS}
    assert f'DECIDED_WORDS = "{DECIDED_WORDS}"' in source
    assert f"{case_text.NOT_JUDGED}: ${{words}}" in source
