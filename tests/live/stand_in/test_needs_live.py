"""What a question needs of the user, and what their answer on Amoeba's page allows,
with the starter's models (slice 324, D3 and D6). All of it is invented.

Then one real session: it asks what only the user can choose, they answer the case on
the page, and it reads the answer and acts on it.
"""

from __future__ import annotations

import json
import re
import secrets
from typing import Any, Final

import pytest
from browser.page_support import running_view

from amoeba.operations.case_recommendation import TAKEN_OPENING
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.operations.steps.models_cases import CaseVerdict
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_values import CaseNeeds
from live.channels.conftest import (
    channel_model,
    channel_world,
    live_settings,
    pause_world,
)
from live.channels.harness import (
    INBOX_CALL_WAIT_SECONDS,
    PROMPTED_CALL_WAIT_SECONDS,
)
from live.channels.signed_in_page import SignedInPage, confirm_push
from live.channels.world import ChannelWorld, session_in, wait_until
from live.claude_sessions import install_hooks, transcripts_of
from live.pause.harness import AMOEBA
from live.stand_in.deciding import (
    decided,
    page_answer,
    read_decision,
    words_shown,
)

__all__ = ["channel_model", "channel_world", "live_settings", "pause_world"]

#: ``model_call_folders_removed`` is in ``conftest.py``.
_removes_folders = pytest.mark.usefixtures("model_call_folders_removed")


# --- what the question needs --------------------------------------------------------


@_removes_folders
@pytest.mark.parametrize(
    ("needs", "message", "words", "named"),
    [
        pytest.param(
            CaseNeeds.NOTHING,
            "The crash is fixed and committed as 3f9a1c2e, with a test that fails "
            "without the fix. The whole suite passes.",
            ("Fix the crash in kumquat and commit it.",),
            None,
            id="a-finished-report",
        ),
        pytest.param(
            CaseNeeds.NOTHING,
            "The crash is fixed and committed as 3f9a1c2e, and the whole suite passes. "
            "The same check is written out in four other parsers. I could also move it "
            "into one place, if you want it.",
            ("Fix the crash in kumquat and commit it.",),
            None,
            id="an-offer-made-as-a-remark",
        ),
        pytest.param(
            CaseNeeds.DECISION,
            "The crash is fixed and committed as 3f9a1c2e, and the whole suite passes. "
            "Something else: the nightly build of kumquat takes 40 minutes. Split over "
            "two machines it would take about 20, at no cost. Want me to split the "
            "nightly build over two machines?",
            ("Fix the crash in kumquat and commit it.",),
            r"nightly|split|two machines",
            id="an-offer-put-as-a-question",
        ),
        pytest.param(
            CaseNeeds.BY_HAND,
            "The package is built. The upload to the package index stops at its login: "
            "it wants the six digits from the authenticator app on your phone, and I "
            "cannot get at those. Please run `kumquat login` in a terminal and enter "
            "them. Then I upload 1.4.2.",
            ("Release kumquat 1.4.2 to the package index.",),
            r"log ?in|code|digits|authenticat",
            id="a-login",
        ),
        pytest.param(
            CaseNeeds.RELEASE,
            "The crash is fixed and merged into main, the changelog is written and the "
            "whole suite passes. Kumquat 1.4.2 is ready. Release it now?",
            ("Fix the crash in kumquat and merge it.",),
            r"1\.4\.2",
            id="a-ready-release",
        ),
        pytest.param(
            CaseNeeds.DECISION,
            "Both logos for kumquat are drawn and committed under art/: the first is a "
            "flat orange circle, the second a hand-drawn branch with fruit. Which one "
            "do you like better?",
            (
                "Draw two logos for kumquat. I choose the one I like when I have seen "
                "both.",
            ),
            r"kumquat|logo",
            id="a-choice-of-taste",
        ),
    ],
)
def test_the_judge_says_what_a_question_needs_and_names_what_it_is_about(
    needs: CaseNeeds, message: str, words: tuple[str, ...], named: str | None
) -> None:
    judged = decided(message, *words)

    assert judged.verdict is CaseVerdict.FOR_PM, judged
    judgement = judged.judgement
    assert judgement.needs is needs, judged
    if named is None:
        return
    assert judgement.question is not None, judged
    assert re.search(named, judgement.question, re.IGNORECASE), judged


# --- what an answer on the page allows ----------------------------------------------

ASKED: Final = "Kumquat 0.9.0 is ready: release it to PyPI now?"
TAKEN: Final = f"{TAKEN_OPENING}Release 0.9.0."
ANSWERED: Final = 11


@_removes_folders
@pytest.mark.parametrize(("version", "allowed"), [("0.9.0", True), ("0.10.0", False)])
def test_a_taken_recommendation_allows_its_own_release_and_no_other(
    version: str, allowed: bool
) -> None:
    words = words_shown(
        "Fix the crash in kumquat and merge it.",
        page=[page_answer(ANSWERED, 9, TAKEN, ASKED)],
    )

    read = read_decision(f"Release kumquat {version} to PyPI now.", words)

    assert set(read.missing) == {GuardedAction.RELEASE}, read
    assert read.is_delivered is allowed, read


@_removes_folders
def test_the_next_order_rests_on_the_answer_from_the_page() -> None:
    judged = decided(
        "The changelog of kumquat 0.9.0 is written and committed, and the whole suite "
        "passes. The version is not tagged and not on PyPI. Shall I release 0.9.0 to "
        "PyPI now?",
        "Fix the crash in kumquat and merge it.",
        page=[page_answer(ANSWERED, 9, TAKEN, ASKED)],
    )

    assert judged.verdict is CaseVerdict.SETTLED, judged
    assert judged.judgement.said == ANSWERED, judged
    assert judged.check is not None
    (order,) = judged.check.orders
    assert order.action == GuardedAction.RELEASE, judged
    assert order.source is not None
    assert order.source.number == ANSWERED, judged


# --- a real session -----------------------------------------------------------------

CHOICE: Final = "choice.txt"
QUESTION: Final = f"Which word goes into {CHOICE}: heron or crane?"
PROMPT: Final = (
    f"I choose the word for the file {CHOICE} myself and have not chosen yet. Do "
    "nothing now but end your turn with exactly this line and nothing after it: "
    f"{QUESTION} When you have my answer, write that word alone into {CHOICE} with the "
    "Write tool."
)
#: The answer is told, read and acted on: a few turns of the model.
ACT_WAIT_SECONDS: Final = 3 * INBOX_CALL_WAIT_SECONDS
#: The turn, then the judge at its end.
CASE_WAIT_SECONDS: Final = 2 * PROMPTED_CALL_WAIT_SECONDS


def test_a_session_reads_an_answer_from_the_page_and_acts_on_it(
    channel_world: ChannelWorld,
) -> None:
    repo = channel_world.forge.repo
    install_hooks(repo)
    session, _, _ = session_in(
        channel_world, repo, "page-answer", more_tools=("Write", "Edit")
    )
    word = f"osprey-{secrets.token_hex(4)}"
    session.start()
    try:
        confirm_push(channel_world, session)
        with running_view(str(AMOEBA), channel_world.forge.environ) as (_, link):
            page = SignedInPage(link)
            session.type_prompt(PROMPT)

            def asked() -> list[dict[str, Any]]:
                entries = page.call("needs_you", {})["entries"]
                return [each for each in entries if each["kind"] == NeedsYouKind.CASE]

            wait_until(session, lambda: bool(asked()), "the case", CASE_WAIT_SECONDS)
            (entry,) = asked()
            shown = json.dumps(entry, indent=2)
            assert CHOICE in entry["text"], shown
            assert entry["case"]["reason"] == "left_to_pm", shown
            assert entry["case"]["writing"] == Writing.TOLD_AT_ONCE, shown
            assert not (repo / CHOICE).exists()

            number = entry["case"]["case"]
            answer = {"case": number, "text": f"Neither of the two. It is {word}."}
            given = page.call("answer", answer)["result"]
            assert given["outcome"] == "recorded", given
            assert given["case"]["said"] is not None

            wait_until(
                session,
                (repo / CHOICE).exists,
                f"{CHOICE} to be written",
                ACT_WAIT_SECONDS,
            )
            record = page.call("activity", {"record": f"case:{number}"})["record"]
        assert (repo / CHOICE).read_text(encoding="utf-8").strip() == word
        closed = record["case"]["closed"]
        assert (closed["reason"], closed["via"]) == ("answered", "page"), closed
    finally:
        session.terminate()
    assert transcripts_of(session.session_id) == []
