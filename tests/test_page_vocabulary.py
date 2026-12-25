"""The page's copies of the hub's values and words are the hub's.

The page is TypeScript and cannot import them, so its source is read as text here."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path

import pytest

from amoeba.answering.values import AnsweredBy
from amoeba.cli.render import needs_you as needs_you_text
from amoeba.cli.render.session import QUESTION_WORDS
from amoeba.operations.answer import AnswerOutcome
from amoeba.operations.dismiss import DismissOutcome
from amoeba.operations.needs_you_models import (
    NeedsYouKind,
    NeedsYouOutcome,
    WaitingWorkKind,
)
from amoeba.operations.session_models import SessionOutcome, SessionRejection
from amoeba.operations.shown_commands import answer_command
from amoeba.store.models import QuestionKey
from amoeba.store.vocabulary import (
    QuestionState,
    ReportSource,
    ResumeOutcome,
    SessionState,
)

PAGE_SOURCE = Path(__file__).parent.parent / "page" / "src"
CONSTANTS = PAGE_SOURCE / "data" / "constants.ts"
NEEDS_YOU_WORDS = PAGE_SOURCE / "needs-you" / "words.ts"
CHECKOUT_PART = PAGE_SOURCE / "session" / "ThisCheckout.tsx"
#: ``answer-command.test.ts`` holds the page's command to the same cases.
ANSWER_CASES = PAGE_SOURCE / "session" / "answer-command.cases.json"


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
        SessionOutcome,
        QuestionState,
        AnsweredBy,
        NeedsYouOutcome,
        NeedsYouKind,
        WaitingWorkKind,
        AnswerOutcome,
        ResumeOutcome,
        DismissOutcome,
    ],
)
def test_the_page_has_every_value_the_hub_sends(enum: type[StrEnum]) -> None:
    assert set(_page_enum(enum.__name__).values()) == {member.value for member in enum}


def test_the_page_has_the_hubs_rejection_of_an_unknown_session() -> None:
    source = CONSTANTS.read_text(encoding="utf-8")
    found = re.search(r'\bconst NO_SUCH_SESSION\s*=\s*"([^"]*)"', source)
    assert found is not None
    assert found.group(1) == SessionRejection.NO_SUCH_SESSION.value


@pytest.mark.parametrize(
    ("path", "name", "words"),
    [
        (CHECKOUT_PART, "QUESTION_WORDS", QUESTION_WORDS),
        (NEEDS_YOU_WORDS, "KIND_WORDS", needs_you_text.KIND_WORDS),
        (NEEDS_YOU_WORDS, "WORK_WORDS", needs_you_text.WORK_WORDS),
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
    "name",
    ["NO_MEMBER", "NO_MACHINE", "NO_AGE", "NO_STOP_REASON", "NO_SESSION_LINE"],
)
def test_the_page_says_what_an_entry_lacks_in_the_clis_words(name: str) -> None:
    source = NEEDS_YOU_WORDS.read_text(encoding="utf-8")
    found = re.search(rf'\bconst {name}\s*=\s*"([^"]*)"', source)
    assert found is not None
    assert found.group(1) == getattr(needs_you_text, name)


def test_the_answer_command_the_page_is_held_to_is_the_clis() -> None:
    cases = json.loads(ANSWER_CASES.read_text(encoding="utf-8"))
    assert cases
    for case in cases:
        key = QuestionKey(case["run_id"], case["paused_at"])
        assert answer_command(key) == case["command"]
