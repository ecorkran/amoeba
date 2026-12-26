"""The page's answer and dismiss, at handler level (slice 383, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any, cast

import pytest
from operations.needs_you_rig import answer_it, wait_on_pm
from operations.work_support import LOGS

from amoeba.operations.steps.models import CLAIM_WORK
from amoeba.store.answers import record_resume
from amoeba.store.vocabulary import ResumeOutcome
from amoeba.wire.protocol import HELLO_CALL, DoneReply
from hub.call_support import BETA_TOKEN, NOW, result_of
from hub.page_rig import (
    KEY,
    NOW_TEXT,
    Page,
    answer_document,
    dismiss_document,
    open_page,
)


@pytest.fixture
def page(tmp_path: Path) -> Iterator[Page]:
    with open_page(tmp_path) as opened:
        yield opened


# --- an answer and a dismissal ------------------------------------------------------


def test_an_answer_is_the_owners_and_that_machines_next_tick_claims_the_resume(
    page: Page,
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    page.hub.call(HELLO_CALL, {}, token=BETA_TOKEN)

    recorded = page.done("answer", answer_document())

    assert recorded["claim"] is None
    result = recorded["result"]
    assert result["outcome"] == "recorded"
    assert result["resume"] is None
    assert result["waiting_on_machine"] == {
        "machine": "beta",
        "last_called_at": NOW_TEXT,
    }
    owner = page.rig.beta.owner_id
    stored = "SELECT owner_id, via, answer, resume_claim_id FROM answers"
    assert page.hub.rows(stored) == [(owner, "page", "300 lines", None)]
    assert page.opened == {"read": 0, "write": 1}
    assert page.kinds() == []

    logs = {"logs_dir": LOGS}
    other = result_of(page.hub.call(CLAIM_WORK.name, logs, call_id="alpha-1"))
    claimed = result_of(
        page.hub.call(CLAIM_WORK.name, logs, token=BETA_TOKEN, call_id="beta-1")
    )
    assert isinstance(other, DoneReply) and isinstance(claimed, DoneReply)
    assert other.result["items"] == []
    (item,) = cast("list[dict[str, Any]]", claimed.result["items"])
    assert (item["kind"], item["run_id"]) == ("resume", KEY.run_id)
    assert item["answer_seq"] == result["answer_seq"]


def test_an_answer_for_a_machine_that_was_removed_is_not_delivered(page: Page) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    with page.rig.store.write() as transaction:
        transaction.execute("UPDATE questions SET machine_id = NULL")

    result = page.done("answer", answer_document())["result"]

    assert result["waiting_on_machine"] is None
    assert result["resume"]["outcome"] == "not_delivered"


def test_a_dismissal_closes_the_question_and_leaves_the_list(page: Page) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)

    result = page.done("dismiss", dismiss_document())

    assert (result["outcome"], result["closed_detail"]) == ("dismissed", "not now")
    assert page.kinds() == []


def test_a_refused_resume_dismissed_is_closed_and_its_answer_not_delivered(
    page: Page,
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    answer_it(page.rig, KEY, ResumeOutcome.REFUSED)

    assert page.done("dismiss", dismiss_document())["outcome"] == "dismissed"

    assert page.kinds() == []
    assert page.hub.rows("SELECT resume_outcome FROM answers") == [("not_delivered",)]


def test_a_refused_resume_answered_goes_and_returns_when_refused_again(
    page: Page,
) -> None:
    wait_on_pm(page.rig, KEY, machine=page.rig.beta)
    answer_it(page.rig, KEY, ResumeOutcome.REFUSED)
    assert page.kinds() == [("refused_resume", KEY.run_id)]

    result = page.done("answer", answer_document(text="again"))["result"]

    assert page.kinds() == []
    with page.rig.store.write() as transaction:
        assert record_resume(
            transaction,
            int(result["answer_seq"]),
            ResumeOutcome.REFUSED,
            detail="the pipeline is locked",
            log=None,
            at=NOW,
            claim_id=None,
        )
    entries = page.done("needs_you", {})["entries"]
    (entry,) = entries
    assert entry["kind"] == "refused_resume"
    run = entry["run"]
    assert (run["answer"], run["resume_detail"]) == ("again", "the pipeline is locked")
