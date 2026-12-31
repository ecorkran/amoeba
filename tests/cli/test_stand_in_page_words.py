"""An answer on Amoeba's page, from the hub's terms to the agent (slice 324, D6): the
hook, the judge, the check and the hub, with a ``claude`` that says what a test tells
it."""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from looking_claude import Script, write_looking_claude
from operations.check_support import check_reply, listed
from operations.page_words_rig import PageRig
from transcript_entries import TEXT, pm_prompt

from amoeba.config.home import state_layout
from amoeba.operations.grants import MISSING_TEXTS, Missing
from amoeba.operations.local_store import open_state_store
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from cli.stand_in_support import SESSION, Stop, cases, reason_in, session_input

YES = "Yes, delete the old store."
DECISION = "Delete the store of version 1."


def _asked_and_answered(text: str = YES) -> int:
    """The session's first case, answered on the page ten minutes ago; the number of
    the user's words."""
    with open_state_store(state_layout()) as store:
        rig = PageRig(store)
        rig.now = datetime.now(UTC) - timedelta(minutes=10)
        return rig.answers_on_page(rig.asks(SESSION), text)


def _claude_says(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, number: int, words: str
) -> None:
    """A judge that decides on record ``number``, and a check that finds ``words``
    there."""
    order = listed("destroy", f"said {number}", words)
    verdict = {"verdict": "settled", "text": DECISION, "said": number}
    script = Script((), verdict, checks=check_reply(order))
    programs = write_looking_claude(tmp_path / "claude", tmp_path / "asked", script)
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")


def test_the_answer_is_quoted_to_the_agent_and_is_in_the_cases_basis(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    earlier = datetime.now(UTC) - timedelta(hours=1)
    session = session_input(tmp_path, pm_prompt("Tidy up.", "p1", earlier), TEXT)
    number = _asked_and_answered()
    _claude_says(monkeypatch, tmp_path, number, "delete the old store")

    code, out, err = stop(session)

    assert (code, err) == (0, "")
    reason = reason_in(out)
    assert DECISION in reason
    assert f"record {number}" in reason and "on Amoeba's page" in reason
    assert f'"{YES}"' in reason
    case = cases()[-1]
    assert case.status.state is CaseState.SETTLED
    (basis,) = case.based_on
    assert (basis.kind, basis.number, basis.text, basis.question) == (
        BasisKind.SAID,
        number,
        YES,
        "Release 0.9.0 now?",
    )


def test_a_second_time_it_allows_nothing(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    earlier = datetime.now(UTC) - timedelta(hours=1)
    session = session_input(tmp_path, pm_prompt("Tidy up.", "p1", earlier), TEXT)
    _claude_says(monkeypatch, tmp_path, _asked_and_answered(), "delete the old store")
    stop(session)

    assert stop(session) == (0, "", "")

    case = cases()[-1]
    assert case.status.reason is CaseReason.NO_GRANT
    assert case.detail is not None
    assert MISSING_TEXTS[Missing.NOT_ENOUGH] in case.detail
