"""``session_report``: whose session, which reports count and the line (slice 381, D1,
D2, D4, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from store.message_support import NOW

from amoeba.operations.steps.dispatch import StepDocumentError
from amoeba.operations.steps.models_report import (
    REPORT_LINE_MAX_CHARS,
    SessionReportOutcome,
    clean_line,
)
from amoeba.store.store import Store
from operations.message_support import RECIPIENT, THIRD, open_message_store
from operations.session_report_rig import (
    CLIENT,
    agent_report,
    hook_report,
    newest,
    report,
    shown,
)
from operations.session_steps_rig import SESSION_ID, STALE, run_tick

RECORDED = SessionReportOutcome.RECORDED
SUPERSEDED = SessionReportOutcome.SUPERSEDED
NO_SESSION = SessionReportOutcome.NO_SESSION
OTHER = "b" * 32
CONVERSATION = "afbf79d5-ff02-41e0-b2cf-785195a13f2e"
OUTSIDE = {"not_a_project": "no project here"}
MARKER = "XQZMARKERXQZ"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


# --- the line ---------------------------------------------------------------------


def test_a_line_of_markup_breaks_and_5000_characters_is_one_line_of_200() -> None:
    text = "<b>now</b>\r\n\tand\x1b[2J \u200bthen\x00 " + "x" * 5000

    line = clean_line(text)

    assert line is not None
    assert line.startswith("<b>now</b> and[2J then xxx")
    assert len(line) == REPORT_LINE_MAX_CHARS == 200
    assert line.endswith("x…")


def test_a_line_of_exactly_the_limit_is_not_cut() -> None:
    assert clean_line("x" * 200) == "x" * 200


@pytest.mark.parametrize("text", ["", " \n\t ", "\x00\x1b", "\u200b"])
def test_a_line_with_nothing_to_show_is_none(text: str) -> None:
    assert clean_line(text) is None


def test_the_step_cleans_the_line_it_is_given(store: Store) -> None:
    run_tick(store, client_process=CLIENT)

    report(store, agent_report(line="one\ntwo   three\x07"))
    assert shown(store) == ("working", "one two three")

    report(store, hook_report(line=" \n "))
    assert shown(store) == ("working", None)


# --- whose session ----------------------------------------------------------------


def test_an_agent_reports_by_its_session_id(store: Store) -> None:
    run_tick(store)
    later = NOW + timedelta(seconds=5)

    assert report(store, agent_report("waiting", "Which name?"), later) is RECORDED

    found = newest(store)
    assert found is not None
    assert (found.state.value, found.line) == ("waiting", "Which name?")
    assert (found.source.value, found.hook_order) == ("agent", None)
    assert (found.member_id, found.machine) == (RECIPIENT, "local")
    assert found.reported_at == later


def test_two_sessions_in_one_checkout_are_told_apart_by_client_process(
    store: Store,
) -> None:
    run_tick(store, client_process=CLIENT)
    run_tick(store, session_id=OTHER, client_process=5353)

    assert report(store, hook_report("working")) is RECORDED
    assert report(store, hook_report("idle", client_process=5353)) is RECORDED

    assert shown(store) == ("working", None)
    assert shown(store, OTHER) == ("idle", None)
    found = newest(store)
    assert found is not None
    assert (found.source.value, found.hook_order) == ("hook", 100)


def test_a_restarted_server_gets_the_report_while_the_old_row_is_live(
    store: Store,
) -> None:
    run_tick(store, client_process=CLIENT)
    run_tick(store, NOW + timedelta(seconds=2), session_id=OTHER, client_process=CLIENT)

    assert report(store, hook_report(), NOW + timedelta(seconds=3)) is RECORDED

    assert shown(store) is None
    assert shown(store, OTHER) == ("working", None)


@pytest.mark.parametrize("document", [agent_report(), hook_report()])
def test_a_session_whose_heartbeat_is_stale_gets_no_report(
    store: Store, document: dict[str, Any]
) -> None:
    run_tick(store, client_process=CLIENT)

    assert report(store, document, NOW + STALE) is NO_SESSION

    assert shown(store) is None


def test_a_report_with_no_session_says_whether_the_checkout_is_a_members(
    store: Store,
) -> None:
    assert report(store, agent_report()) is NO_SESSION
    assert report(store, hook_report()) is NO_SESSION
    not_member = SessionReportOutcome.NOT_MEMBER
    assert report(store, hook_report(here=OUTSIDE)) is not_member
    assert report(store, hook_report(here={"project_id": "other"})) is not_member


@pytest.mark.parametrize("here", [OUTSIDE, {"project_id": THIRD}])
def test_a_session_whose_agent_changed_directory_still_reports(
    store: Store, here: dict[str, str]
) -> None:
    run_tick(store, client_process=CLIENT)

    assert report(store, hook_report(here=here)) is RECORDED

    found = newest(store)
    assert found is not None
    assert found.member_id == RECIPIENT


# --- order ------------------------------------------------------------------------


def test_a_dialogs_waiting_that_lands_after_its_answer_is_dropped(store: Store) -> None:
    run_tick(store, client_process=CLIENT)
    report(store, hook_report("working", "Answered: Merge?", order=200))

    assert report(store, hook_report("waiting", "Merge?", order=100)) is SUPERSEDED
    assert report(store, hook_report("waiting", "Merge?", order=200)) is SUPERSEDED

    assert shown(store) == ("working", "Answered: Merge?")
    assert report(store, hook_report("waiting", "Again?", order=201)) is RECORDED


def test_an_agents_report_is_always_added_and_does_not_reset_the_order(
    store: Store,
) -> None:
    run_tick(store, client_process=CLIENT)
    report(store, hook_report("working", order=200))

    assert report(store, agent_report("waiting", "Which name?")) is RECORDED

    assert shown(store) == ("waiting", "Which name?")
    assert report(store, hook_report("idle", "Done", order=150)) is SUPERSEDED


def test_each_session_has_its_own_order(store: Store) -> None:
    run_tick(store, client_process=CLIENT)
    run_tick(store, session_id=OTHER, client_process=5353)
    report(store, hook_report(order=200))

    assert report(store, hook_report(order=100, client_process=5353)) is RECORDED


@pytest.mark.parametrize(
    "asked",
    [hook_report("waiting", "Merge?"), agent_report("waiting", "Merge?")],
    ids=["dialog", "agent"],
)
def test_a_permission_notification_leaves_the_question_that_is_shown(
    store: Store, asked: dict[str, Any]
) -> None:
    run_tick(store, client_process=CLIENT)
    report(store, asked)

    assert report(store, hook_report("waiting", order=300)) is SUPERSEDED

    assert shown(store) == ("waiting", "Merge?")


def test_a_permission_prompt_while_working_is_waiting_with_no_line(
    store: Store,
) -> None:
    run_tick(store, client_process=CLIENT)
    assert report(store, hook_report("waiting", order=1)) is RECORDED
    report(store, hook_report("working", order=2))

    assert report(store, hook_report("waiting", order=3)) is RECORDED

    assert shown(store) == ("waiting", None)


def test_a_waiting_with_a_line_replaces_a_waiting(store: Store) -> None:
    run_tick(store, client_process=CLIENT)
    report(store, hook_report("waiting", order=1))

    assert report(store, hook_report("waiting", "Merge?", order=2)) is RECORDED

    assert shown(store) == ("waiting", "Merge?")


def test_a_turn_end_that_reads_as_idle_leaves_what_the_agent_waits_for(
    store: Store,
) -> None:
    run_tick(store, client_process=CLIENT)
    report(store, hook_report("working", order=100))
    report(store, agent_report("waiting", "Paste the token into .env"))

    assert report(store, hook_report("idle", "Paste it", order=200)) is SUPERSEDED

    assert shown(store) == ("waiting", "Paste the token into .env")
    assert report(store, hook_report("working", order=300)) is RECORDED
    assert report(store, hook_report("idle", "Done", order=400)) is RECORDED
    assert shown(store) == ("idle", "Done")


def test_a_turn_end_that_reads_as_idle_ends_a_hooks_waiting(store: Store) -> None:
    run_tick(store, client_process=CLIENT)
    report(store, hook_report("waiting", order=100))

    assert report(store, hook_report("idle", "Done", order=200)) is RECORDED

    assert shown(store) == ("idle", "Done")


# --- the conversation (382, D1) -----------------------------------------------------


def test_a_report_keeps_the_conversation_it_names(store: Store) -> None:
    run_tick(store, client_process=CLIENT)

    assert report(store, hook_report(conversation=CONVERSATION)) is RECORDED

    found = newest(store)
    assert found is not None
    assert found.conversation_id == CONVERSATION


def test_a_report_without_a_conversation_is_recorded_with_none(store: Store) -> None:
    run_tick(store, client_process=CLIENT)
    document = hook_report("working", "Reading")
    del document["conversation"]

    assert report(store, document) is RECORDED

    found = newest(store)
    assert found is not None
    assert (found.line, found.conversation_id) == ("Reading", None)


@pytest.mark.parametrize("conversation", ["", f"{MARKER} it", MARKER * 6, 7])
def test_a_malformed_conversation_is_refused_and_not_quoted(
    store: Store, conversation: object
) -> None:
    run_tick(store, client_process=CLIENT)

    with pytest.raises(StepDocumentError) as refused:
        report(store, {**hook_report(), "conversation": conversation})

    assert "conversation" in str(refused.value)
    assert MARKER not in str(refused.value)
    assert newest(store) is None


# --- refused documents ------------------------------------------------------------


@pytest.mark.parametrize(
    "change",
    [
        {"client_process": CLIENT},
        {"session_id": None},
        {"session_id": "not a session id"},
        {"hook_order": 5},
        {"here": OUTSIDE},
        {"state": "asleep"},
        {"client_process": 0, "session_id": None, "hook_order": 1, "here": OUTSIDE},
        {
            "client_process": CLIENT,
            "session_id": None,
            "hook_order": 2**63,
            "here": OUTSIDE,
        },
        {"client_process": CLIENT, "session_id": None, "here": OUTSIDE},
        {"client_process": CLIENT, "session_id": None, "hook_order": 1},
    ],
)
def test_a_report_that_names_no_one_session_is_refused_without_its_line(
    store: Store, change: dict[str, Any]
) -> None:
    run_tick(store, client_process=CLIENT)

    with pytest.raises(StepDocumentError) as refused:
        report(store, {**agent_report(line=MARKER), **change})

    assert MARKER not in str(refused.value)
    assert shown(store, SESSION_ID) is None
