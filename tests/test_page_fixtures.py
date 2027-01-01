"""The page's fixtures hold the bodies the hub gives (380 UI Specifications).

The app and the hub cannot drift apart without a test failing: the page's Vitest test
parses the same files with its Zod schemas."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import BaseModel, TypeAdapter

from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.operations.activity_models import (
    ActivityLineView,
    ActivityOutcome,
    ActivityRecord,
    ActivityResult,
)
from amoeba.operations.answer import AnswerOutcome, AnswerRecorded
from amoeba.operations.dismiss import DismissOutcome, DismissRejection, DismissResult
from amoeba.operations.list_registry import (
    MachinesView,
    MembersView,
    ProgramsView,
    StandingView,
)
from amoeba.operations.list_rules import RulesState, RulesView
from amoeba.operations.list_sessions import (
    BOARD_STATE_ORDER,
    BoardState,
    SessionsView,
    board_key,
    board_state,
)
from amoeba.operations.mandate_models import (
    CarryStopOutcome,
    CarryStopResult,
    MandatesView,
)
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_texts import page_sentence
from amoeba.operations.mark_read import MarkReadResult
from amoeba.operations.needs_you_models import (
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouResult,
    Stalls,
    WaitingWorkKind,
)
from amoeba.operations.needs_you_order import in_order
from amoeba.operations.page_mandate_models import (
    GiveMandateOutcome,
    GiveMandateRejection,
    GiveMandateResult,
)
from amoeba.operations.session_models import SessionOutcome, SessionResult
from amoeba.operations.user_message_models import (
    CancelMessageOutcome,
    CancelMessageRejection,
    CancelMessageResult,
    WriteToSessionOutcome,
    WriteToSessionRejection,
    WriteToSessionResult,
    Writing,
)
from amoeba.store.case_measure import PERIOD, PERIODS
from amoeba.store.case_values import (
    BasisKind,
    CaseClosedReason,
    CaseReason,
    CaseState,
)
from amoeba.store.mandate_values import MandateState
from amoeba.store.vocabulary import (
    KIND_OF_EVENT,
    ActivityEvent,
    ActivityKind,
    UserMessageState,
)
from amoeba.wire.protocol import (
    REFUSAL_STATUS,
    DoneReply,
    RefusalCode,
    RefusedReply,
)

PAGE_DIRECTORY = Path(__file__).parent.parent / "page"
FIXTURE_DIRECTORY = PAGE_DIRECTORY / "fixtures"
FIXTURES = sorted(FIXTURE_DIRECTORY.glob("*.json"))
#: The reads' fixture keys and the model each one's done body is read into.
READS: dict[str, type[BaseModel]] = {
    "machines": MachinesView,
    "sessions": SessionsView,
    "needsYou": NeedsYouResult,
    "programs": ProgramsView,
    "allPrograms": ProgramsView,
    "members": MembersView,
    "standing": StandingView,
    "rules": RulesView,
    "mandates": MandatesView,
    "markRead": MarkReadResult,
}
#: The writes' fixture keys and what each one's done body is read into.
WRITES: dict[str, TypeAdapter[Any]] = {
    "answer": TypeAdapter(AnswerRecorded),
    "dismiss": TypeAdapter(DismissResult),
    "carryStop": TypeAdapter(CarryStopResult),
    "writeToSession": TypeAdapter(WriteToSessionResult),
    "cancelMessage": TypeAdapter(CancelMessageResult),
    "giveMandate": TypeAdapter(GiveMandateResult),
}
#: Those of them that are for a question, by its run or its case.
QUESTION_WRITES = ("answer", "dismiss")


def _fixture(path: Path) -> dict[str, Any]:
    return cast("dict[str, Any]", json.loads(path.read_text(encoding="utf-8")))


def _session_routes(fixture: dict[str, Any]) -> list[dict[str, Any]]:
    """Every ``session`` reply of a set, a dropped connection left out."""
    routes = [*fixture["session"]["byId"].values(), fixture["session"]["other"]]
    return [route for route in routes if not route.get("drop")]


def _write_routes(fixture: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """Every reply of a write of a set, a dropped connection left out."""
    chosen = ("byRun", "byCase") if key in QUESTION_WRITES else ("byId",)
    routes = [route for name in chosen for route in fixture[key][name].values()]
    routes.append(fixture[key]["other"])
    return [route for route in routes if not route.get("drop")]


def _activity(fixture: dict[str, Any]) -> dict[str, Any] | None:
    """What a set's ``activity`` is worked out from; ``None`` for one plain reply."""
    activity = fixture["activity"]
    return activity if "lines" in activity else None


def _lines(fixture: dict[str, Any]) -> list[ActivityLineView]:
    activity = _activity(fixture)
    assert activity is not None
    return [ActivityLineView.model_validate(line) for line in activity["lines"]]


def test_the_five_sets_are_there() -> None:
    assert [path.stem for path in FIXTURES] == [
        "empty",
        "full",
        "older-hub",
        "signed-out",
        "unreachable",
    ]


@pytest.mark.parametrize("path", FIXTURES, ids=lambda path: path.stem)
def test_every_done_body_validates_into_the_operation_result(path: Path) -> None:
    fixture = _fixture(path)
    for key, model in READS.items():
        route = fixture[key]
        if route.get("drop"):
            continue
        reply = route["body"]
        if reply["outcome"] == "done":
            assert route["status"] == 200
            DoneReply.model_validate(reply)
            model.model_validate(reply["result"])
    for route in _session_routes(fixture):
        if route["body"]["outcome"] == "done":
            assert route["status"] == 200
            DoneReply.model_validate(route["body"])
            SessionResult.model_validate(route["body"]["result"])
    for key, adapter in WRITES.items():
        for route in _write_routes(fixture, key):
            if route["body"]["outcome"] == "done":
                assert route["status"] == 200
                DoneReply.model_validate(route["body"])
                adapter.validate_python(route["body"]["result"])


@pytest.mark.parametrize("path", FIXTURES, ids=lambda path: path.stem)
def test_every_refused_body_is_a_refused_reply_with_a_known_code(path: Path) -> None:
    fixture = _fixture(path)
    routes = [fixture[key] for key in ("signIn", *READS)]
    if _activity(fixture) is None:
        routes.append(fixture["activity"])
    writes = [route for key in WRITES for route in _write_routes(fixture, key)]
    for route in [*routes, *_session_routes(fixture), *writes]:
        if route.get("drop") or route["body"]["outcome"] != "refused":
            continue
        refused = RefusedReply.model_validate(route["body"])
        assert refused.code in set(RefusalCode)
        assert route["status"] == REFUSAL_STATUS[RefusalCode(refused.code)]


@pytest.mark.parametrize("path", FIXTURES, ids=lambda path: path.stem)
def test_every_activity_validates_as_a_list_and_as_each_record(path: Path) -> None:
    fixture = _fixture(path)
    activity = _activity(fixture)
    if activity is None:
        # Dropped or refused, as every other call of the set.
        assert fixture["activity"].get("drop") or fixture["activity"]["status"] != 200
        return
    listed = {"notice": activity["notice"], "lines": activity["lines"]}
    ActivityResult.model_validate({"outcome": ActivityOutcome.LISTED, **listed})
    for shown in activity["records"].values():
        ActivityResult.model_validate({"outcome": ActivityOutcome.SHOWN, **shown})


def test_full_has_a_line_of_every_event_in_the_hubs_order() -> None:
    lines = _lines(_fixture(FIXTURE_DIRECTORY / "full.json"))
    order = list(ActivityEvent)
    assert {line.event for line in lines} == set(ActivityEvent)
    assert all(line.kind is KIND_OF_EVENT[line.event] for line in lines)
    assert len(lines) > ACTIVITY_PAGE_SIZE
    assert lines == sorted(
        lines, key=lambda line: (-line.at.timestamp(), order.index(line.event))
    )


def test_full_has_a_record_of_every_kind_that_says_what_its_lines_say() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    activity = _activity(fixture)
    assert activity is not None
    records = {
        name: ActivityRecord.model_validate(shown["record"])
        for name, shown in activity["records"].items()
    }
    assert {record.kind for record in records.values()} == set(ActivityKind)
    lines = {f"{line.kind}:{line.id}": line for line in _lines(fixture)}
    for name, record in records.items():
        line = lines[name]
        assert (record.kind, record.id) == (line.kind, line.id)
        assert (record.member, record.machine) == (line.member, line.machine)
        assert record.session == line.session


def test_full_has_a_case_in_every_state_with_a_reason_of_every_sort() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    activity = _activity(fixture)
    assert activity is not None
    records = [
        ActivityRecord.model_validate(shown["record"])
        for shown in activity["records"].values()
    ]
    cases = {each.id: each.case for each in records if each.case is not None}
    assert {case.state for case in cases.values()} == set(CaseState)
    assert {case.reason for case in cases.values()} == {*CaseReason, None}
    assert {case.closed.reason for case in cases.values() if case.closed} == set(
        CaseClosedReason
    )
    basis = [item.kind for case in cases.values() for item in case.based_on]
    assert set(basis) == set(BasisKind)
    lines = [line for line in _lines(fixture) if line.kind is ActivityKind.CASE]
    assert {line.id for line in lines} == set(cases)
    for line in lines:
        case = cases[line.id]
        assert (line.about, line.state) == (case.asked, case.state)
        if line.event is ActivityEvent.CASE_OPENED:
            assert (line.at, line.detail) == (case.opened_at, case.reason)
            assert line.text == (case.decision or case.detail)
        else:
            assert case.closed is not None
            assert (line.at, line.detail) == (case.closed.at, case.closed.reason)
            assert line.text == case.closed.words


def test_full_has_more_than_a_page_of_unread_answers_and_some_cases() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    activity = _activity(fixture)
    assert activity is not None
    unread = [
        int(line.id)
        for line in _lines(fixture)
        if line.kind in {ActivityKind.AMOEBA_ANSWER, ActivityKind.PM_ANSWER}
        and int(line.id) > activity["marker"]
    ]
    assert len(unread) > ACTIVITY_PAGE_SIZE
    decided = [
        record["record"]["case"]["decision_no"]
        for record in activity["records"].values()
        if record["record"]["case"] is not None
    ]
    unread_cases = [
        number
        for number in decided
        if number is not None and number > activity["cases_marker"]
    ]
    assert 0 < len(unread_cases) < len([each for each in decided if each is not None])
    marked = MarkReadResult.model_validate(fixture["markRead"]["body"]["result"])
    assert (marked.previous, marked.current) == (activity["marker"], max(unread))
    assert (marked.cases_previous, marked.cases_current) == (
        activity["cases_marker"],
        max(unread_cases),
    )


def test_full_is_the_design_sample() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    machines = MachinesView.model_validate(fixture["machines"]["body"]["result"])
    sessions = SessionsView.model_validate(fixture["sessions"]["body"]["result"])
    assert sum(1 for machine in machines.machines if machine.behind) == 1
    assert any(len(row.programs) == 2 for row in sessions.sessions)
    assert any(not row.programs for row in sessions.sessions)
    assert {board_state(row.report) for row in sessions.sessions} == set(BoardState)
    assert list(sessions.sessions) == sorted(sessions.sessions, key=board_key)


def _full_result[View: BaseModel](key: str, model: type[View]) -> View:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    return model.model_validate(fixture[key]["body"]["result"])


def test_full_has_a_checkout_in_every_state_as_its_members_have_them() -> None:
    members = _full_result("members", MembersView).members
    rows = _full_result("rules", RulesView).rules
    assert {row.state for row in rows} == set(RulesState)
    of_members = [
        (member.project_id, checkout.machine, checkout.path)
        for member in members
        for checkout in member.checkouts
    ]
    of_rows = [(row.member_id, row.machine, row.path) for row in rows if row.machine]
    assert of_rows == of_members
    assert {member.project_id for member in members if not member.checkouts} == {
        row.member_id for row in rows if row.state is RulesState.NO_CHECKOUT
    }


def test_full_lists_the_members_as_a_browser_gets_them() -> None:
    """With nothing of a calling machine, and no wake command (385 D6)."""
    for member in _full_result("members", MembersView).members:
        assert (member.path, member.in_context_forge) == (None, False)
        commands = [checkout.wake_command for checkout in member.checkouts]
        assert {member.wake_command, *commands} == {None}


def test_full_has_a_shared_member_and_a_program_with_none() -> None:
    programs = _full_result("allPrograms", ProgramsView).programs
    members = _full_result("members", MembersView).members
    filled = tuple(program for program in programs if program.members)
    assert filled == _full_result("programs", ProgramsView).programs
    assert len(filled) < len(programs)
    for member in members:
        inside = [row.program for row in programs if member.project_id in row.members]
        assert list(member.programs) == inside
        assert {pair.program for pair in member.depends_on} <= set(inside)
    assert any(len(member.programs) == 2 for member in members)


def test_full_has_a_page_for_each_card_and_for_an_ended_session() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    rows = SessionsView.model_validate(fixture["sessions"]["body"]["result"]).sessions
    pages = {
        session_id: SessionResult.model_validate(route["body"]["result"])
        for session_id, route in fixture["session"]["byId"].items()
    }
    for row in rows:
        assert pages.pop(row.session_id).session == row
    (ended,) = pages.values()
    assert ended.outcome is SessionOutcome.ENDED


def test_full_has_an_entry_of_every_kind_in_the_hubs_order() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    result = NeedsYouResult.model_validate(fixture["needsYou"]["body"]["result"])
    assert result.entries == in_order(result.entries)
    assert {entry.kind for entry in result.entries} == set(NeedsYouKind)
    assert {entry.part for entry in result.entries} == set(NeedsYouPart)
    work = [each for machine in result.machines for each in machine.waiting_work]
    assert [each.kind for each in work] == [WaitingWorkKind.ANSWER]
    assert any(machine.runs_reported_at is None for machine in result.machines)


@pytest.mark.parametrize("name", ["full", "empty"])
def test_the_measure_is_seven_days_that_end_at_the_hubs_time(name: str) -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / f"{name}.json")
    result = NeedsYouResult.model_validate(fixture["needsYou"]["body"]["result"])
    ends = [period.until for period in result.measure]
    now = datetime.fromisoformat(fixture["hub_time"])
    assert ends == [now - PERIOD * number for number in range(PERIODS)]
    assert all(period.until - period.since == PERIOD for period in result.measure)


def test_full_lists_the_cases_that_its_records_say_wait_on_the_pm() -> None:
    activity = _activity(_fixture(FIXTURE_DIRECTORY / "full.json"))
    assert activity is not None
    records = [
        ActivityRecord.model_validate(shown["record"]).case
        for shown in activity["records"].values()
    ]
    waiting = {
        case.case: case
        for case in records
        if case is not None and case.state is CaseState.FOR_PM
    }
    entries = _full_result("needsYou", NeedsYouResult).entries
    listed = {entry.case.case: entry for entry in entries if entry.case is not None}
    assert set(listed) == set(waiting)
    for number, entry in listed.items():
        case, record = entry.case, waiting[number]
        assert case is not None
        assert entry.text == (record.question or record.asked)
        assert (entry.member, entry.machine) == (record.member, record.machine)
        assert (case.reason, case.not_judged) == (record.reason, record.not_judged)
        assert [each.fact for each in case.looked_at] == [
            look_up.fact for look_up in record.look_ups
        ]
    assert {entry.case.writing for entry in listed.values() if entry.case} == set(
        Writing
    )


def test_full_answers_each_write_as_the_hub_does() -> None:
    """An answer for a machine that is asleep and for a removed one, a dismissal, and a
    question that no longer waits."""
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    recorded = {
        run_id: WRITES["answer"].validate_python(route["body"]["result"])
        for run_id, route in fixture["answer"]["byRun"].items()
    }
    for run_id, answer in recorded.items():
        assert answer.claim is None
        assert answer.result.outcome is AnswerOutcome.RECORDED
        assert answer.result.key.run_id == run_id
        # The page has no machine of its own, so one of the two is always said.
        assert (answer.result.resume is None) != (
            answer.result.waiting_on_machine is None
        )
    assert {answer.result.resume is None for answer in recorded.values()} == {
        True,
        False,
    }
    for route in fixture["dismiss"]["byRun"].values():
        dismissed = WRITES["dismiss"].validate_python(route["body"]["result"])
        assert dismissed.outcome is DismissOutcome.DISMISSED
    for key in QUESTION_WRITES:
        assert fixture[key]["other"]["body"]["code"] == RefusalCode.NOT_WAITING


def test_full_answers_and_dismisses_each_case_it_lists() -> None:
    """What was told is what the entry said would be, and words typed on the page have
    a number."""
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    listed = NeedsYouResult.model_validate(fixture["needsYou"]["body"]["result"])
    cases = {str(entry.case.case): entry.case for entry in listed.entries if entry.case}

    assert set(fixture["answer"]["byCase"]) == set(cases)
    assert set(fixture["dismiss"]["byCase"]) == set(cases)
    for number, case in cases.items():
        route = fixture["answer"]["byCase"][number]
        done = WRITES["answer"].validate_python(route["body"]["result"]).result.case
        assert (done.number, done.writing) == (case.case, case.writing)
        # The user's own words close every case but that of a held mandate.
        assert done.stays_open == (case.reason is CaseReason.MANDATE_HELD)
        told = case.writing in (Writing.TOLD_AT_ONCE, Writing.WHEN_IT_CHECKS)
        assert done.message == (f"user:{done.said}" if told else None)
        route = fixture["dismiss"]["byCase"][number]
        closed = WRITES["dismiss"].validate_python(route["body"]["result"])
        if case.mandate is not None:
            assert closed.rejection is DismissRejection.MANDATE_WAITS
            continue
        assert closed.outcome is DismissOutcome.DISMISSED
        assert closed.case.number == case.case


def test_full_stops_each_mandate_that_waits_for_a_case() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    entries = _full_result("needsYou", NeedsYouResult).entries
    waiting = {
        str(entry.case.mandate.mandate): entry
        for entry in entries
        if entry.case is not None and entry.case.mandate is not None
    }

    listed = _full_result("mandates", MandatesView).mandates
    assert set(fixture["carryStop"]["byId"]) == {str(one.mandate) for one in listed}
    # One that is stopped as asked, and one whose session has to be started again.
    assert {entry.run_on for entry in waiting.values()} == {None, "laptop"}
    for number, entry in waiting.items():
        assert entry.stalls is Stalls.MANDATE
        assert entry.commands[-1] == f"amoeba carry-stop {number}"
        route = fixture["carryStop"]["byId"][number]
        stopped = WRITES["carryStop"].validate_python(route["body"]["result"])
        assert stopped.outcome is CarryStopOutcome.STOPPED
        assert str(stopped.mandate.mandate) == number
        assert stopped.mandate.machine == entry.machine


def test_full_lists_the_mandates_as_their_entries_say() -> None:
    view = _full_result("mandates", MandatesView)
    entries = {
        entry.case.case: entry
        for entry in _full_result("needsYou", NeedsYouResult).entries
        if entry.case is not None
    }

    assert view.notice is not None
    states = [one.state for one in view.mandates]
    assert states == [MandateState.HELD, MandateState.HELD, MandateState.STANDING]
    for one in view.mandates:
        if one.hold is None:
            continue
        entry = entries[one.hold.case]
        assert entry.case is not None and entry.case.mandate is not None
        assert (entry.text, entry.since) == (one.hold.question, one.state_changed_at)
        shown = entry.case.mandate
        assert (shown.mandate, shown.initiative) == (one.mandate, one.parts.initiative)
        assert (shown.step, shown.steps_left) == (one.step, one.steps_left)


def test_full_gives_a_mandate_and_refuses_each_session_that_cannot() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    given = {
        session_id: GiveMandateResult.model_validate(route["body"]["result"])
        for session_id, route in fixture["giveMandate"]["byId"].items()
    }

    done = given["session-4"]
    assert done.outcome is GiveMandateOutcome.GIVEN
    assert done.mandate is not None and done.message is not None
    parts = MandateParts.model_validate(done.mandate.parts.model_dump())
    assert done.mandate.words == done.message.text == page_sentence(parts)
    assert done.mandate.said == (done.message.said,)
    assert done.message.mandate == done.mandate.mandate
    assert {one.rejection for one in given.values()} == {
        None,
        GiveMandateRejection.SESSION_BUSY,
        GiveMandateRejection.SESSION_BEHIND,
        GiveMandateRejection.NO_CONVERSATION,
    }
    other = fixture["giveMandate"]["other"]["body"]["result"]
    assert other["rejection"] == GiveMandateRejection.NO_SUCH_SESSION


def test_full_has_a_message_in_every_state_and_a_session_for_each_writing() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    pages = {
        session_id: SessionResult.model_validate(route["body"]["result"])
        for session_id, route in fixture["session"]["byId"].items()
    }
    # A page is of a running session, or has no ``writing``.
    assert {page.writing for page in pages.values()} == {
        *(set(Writing) - {Writing.ENDED}),
        None,
    }
    messages = [each for page in pages.values() for each in page.messages]
    assert {message.state for message in messages} == set(UserMessageState)
    for session_id, page in pages.items():
        assert {message.session_id for message in page.messages} <= {session_id}
        ages = [message.created_at for message in page.messages]
        assert ages == sorted(ages, reverse=True)
    # The same message says the same in every place that shows it.
    shown = {message.id: message for message in messages}
    entries = _full_result("needsYou", NeedsYouResult).entries
    records = [
        ActivityRecord.model_validate(each["record"]).message
        for each in fixture["activity"]["records"].values()
    ]
    for message in [*(entry.message for entry in entries), *records]:
        if message is not None and message.id in shown:
            assert message == shown[message.id]


def test_full_answers_the_writes_for_a_session_and_rejects_each() -> None:
    fixture = _fixture(FIXTURE_DIRECTORY / "full.json")
    written = {
        session_id: WriteToSessionResult.model_validate(route["body"]["result"])
        for session_id, route in fixture["writeToSession"]["byId"].items()
    }
    for session_id, result in written.items():
        if result.outcome is WriteToSessionOutcome.SENT:
            assert result.message is not None
            assert result.message.session_id == session_id
            assert result.message.state is UserMessageState.OPEN
        else:
            assert result.rejection is WriteToSessionRejection.SESSION_BEHIND
    cancelled = {
        message_id: CancelMessageResult.model_validate(route["body"]["result"])
        for message_id, route in fixture["cancelMessage"]["byId"].items()
    }
    for message_id, result in cancelled.items():
        if result.outcome is CancelMessageOutcome.CANCELLED:
            assert result.message is not None
            assert result.message.id == message_id
            assert result.message.state is UserMessageState.CANCELLED
        else:
            assert result.rejection is CancelMessageRejection.NOT_APPLICABLE
    for key, rejection in {
        "writeToSession": WriteToSessionRejection.NO_SUCH_SESSION,
        "cancelMessage": CancelMessageRejection.NO_SUCH_MESSAGE,
    }.items():
        assert fixture[key]["other"]["body"]["result"]["rejection"] == rejection


def test_the_page_has_the_boards_states_in_the_hubs_order() -> None:
    """``BoardState`` in ``layout.ts``, whose order is the columns' (382 D6)."""
    layout = (PAGE_DIRECTORY / "src" / "board" / "layout.ts").read_text(
        encoding="utf-8"
    )
    states = re.search(r"export const BoardState = \{(.*?)\} as const;", layout, re.S)
    assert states is not None
    assert re.findall(r'"([^"]+)"', states.group(1)) == [
        state.value for state in BOARD_STATE_ORDER
    ]
