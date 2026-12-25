"""Requests and rejected calls in the text of ``status`` (slice 240,
D11, D12)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from amoeba.cli.render.commands import CUT_TEXT_NOTE
from amoeba.cli.render.messages import REJECTED_CALLS_SHOWN
from amoeba.cli.render.needs_you import NOTHING_NEEDS_YOU
from amoeba.cli.render.text import COLUMNS
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.message_results import RequestDirection
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.status_models import (
    ClosedNowEntry,
    MemberStatus,
    ProgramStatus,
    RejectedCall,
    RequestEntry,
    StatusOutcome,
    StatusResult,
)
from amoeba.store.vocabulary import ClosedReason, RequestState

NOW = datetime(2026, 11, 14, 12, 0, tzinfo=UTC)
HOME = Path("/home/pm")
MEMBER = MemberName(id="id-core", name="core")


def _request(request_id: str = "ask", **fields: object) -> RequestEntry:
    values: dict[str, object] = {
        "id": request_id,
        "direction": RequestDirection.SENT,
        "other_member": "id-lint",
        "other_name": "lint",
        "subject": "Please add the flag",
        "state": RequestState.OPEN,
        "created_at": NOW - timedelta(hours=3, minutes=5),
        "state_changed_at": NOW - timedelta(hours=3, minutes=5),
        "parent_id": None,
        "child_ids": (),
    }
    return RequestEntry.model_validate({**values, **fields})


def _rejected(number: int = 0) -> RejectedCall:
    return RejectedCall(
        operation="send",
        code="unknown_recipient",
        to_ref=f"nobody-{number}",
        message_id=f"id-{number}",
        parent_id=None,
        detail=f"no such member {number}",
        created_at=NOW - timedelta(minutes=number),
    )


def _text(
    *,
    requests: tuple[RequestEntry, ...] = (),
    rejected: tuple[RejectedCall, ...] = (),
    **fields: object,
) -> str:
    member = MemberStatus(
        member=MEMBER,
        runs=(),
        waiting_on_pm=(),
        requests=requests,
        rejected_calls=rejected,
    )
    values: dict[str, object] = {
        "outcome": StatusOutcome.LISTED,
        "programs": (ProgramStatus(program="trading", members=(member,)),),
        "notice": QUOTED_DATA_NOTICE if requests or rejected else None,
    }
    result = StatusResult.model_validate({**values, **fields})
    return render_waiting(result, now=NOW, home=HOME)


def _headings(text: str) -> list[str]:
    return [line for line in text.splitlines() if line and not line.startswith(" ")]


def test_neither_section_appears_without_requests_or_rejected_calls() -> None:
    assert _text() == NOTHING_NEEDS_YOU + "\n"


def test_a_request_shows_age_state_direction_and_subject_below_the_notice() -> None:
    text = _text(requests=(_request(),))

    assert text == (
        f"{QUOTED_DATA_NOTICE}\n\n"
        f"{NOTHING_NEEDS_YOU}\n\n"
        "Requests: program trading\n"
        "  Member  Id   With     State  Age    Waiting on  Subject\n"
        "  ──────  ───  ───────  ─────  ─────  ──────────  ───────────────────\n"
        "  core    ask  to lint  open   3h 5m  —           Please add the flag\n"
    )


def test_requests_do_not_change_nothing_needs_you() -> None:
    text = _text(requests=(_request(),), rejected=(_rejected(),))

    assert text.startswith(f"{QUOTED_DATA_NOTICE}\n\n{NOTHING_NEEDS_YOU}\n")


def test_a_received_request_says_from_and_an_expired_one_says_expired() -> None:
    text = _text(
        requests=(
            _request(direction=RequestDirection.RECEIVED, state=RequestState.EXPIRED),
        )
    )

    assert "  core    ask  from lint  expired  3h 5m  —           Please" in text


def test_a_request_with_live_children_says_what_it_is_waiting_on() -> None:
    text = _text(requests=(_request(child_ids=("child-1", "child-2")),))

    assert "  child-1, child-2  Please add the flag\n" in text


def test_rejected_calls_show_the_code_and_detail() -> None:
    text = _text(rejected=(_rejected(),))

    assert text == (
        f"{QUOTED_DATA_NOTICE}\n\n"
        f"{NOTHING_NEEDS_YOU}\n\n"
        "Rejected calls: program trading\n"
        "  Member  When              Operation  Code               Detail\n"
        "  ──────  ────────────────  ─────────  ─────────────────  ────────────────\n"
        "  core    2026-11-14 12:00  send       unknown_recipient  no such member 0\n"
    )


def test_only_the_newest_five_rejected_calls_show_with_a_count_of_the_rest() -> None:
    calls = tuple(_rejected(number) for number in range(REJECTED_CALLS_SHOWN + 2))

    text = _text(rejected=calls)

    assert text.count("unknown_recipient") == REJECTED_CALLS_SHOWN
    assert "no such member 4" in text
    assert "no such member 5" not in text
    assert text.endswith("  2 more in amoeba status -j\n")
    assert CUT_TEXT_NOTE not in text


def test_exactly_five_rejected_calls_have_no_more_line() -> None:
    calls = tuple(_rejected(number) for number in range(REJECTED_CALLS_SHOWN))

    assert "more in amoeba status" not in _text(rejected=calls)


def test_the_held_back_calls_of_every_member_are_counted_together() -> None:
    calls = tuple(_rejected(number) for number in range(REJECTED_CALLS_SHOWN + 2))
    members = tuple(
        MemberStatus(
            member=MemberName(id=f"id-{name}", name=name),
            runs=(),
            waiting_on_pm=(),
            requests=(),
            rejected_calls=calls,
        )
        for name in ("core", "lint")
    )

    text = _text(programs=(ProgramStatus(program="trading", members=members),))

    assert text.count("unknown_recipient") == 2 * REJECTED_CALLS_SHOWN
    assert "  4 more in amoeba status -j\n" in text


def test_two_programs_in_scope_add_a_program_column() -> None:
    programs = tuple(
        ProgramStatus(
            program=program,
            members=(
                MemberStatus(
                    member=MemberName(id=f"id-{program}", name=f"{program}-core"),
                    runs=(),
                    waiting_on_pm=(),
                    requests=(_request(),),
                    rejected_calls=(_rejected(),),
                ),
            ),
        )
        for program in ("trading", "tools")
    )

    lines = _text(programs=programs).splitlines()

    assert "Requests: every program" in lines
    headers = [line.split() for line in lines if line.startswith("  Member")]
    assert [header[:2] for header in headers] == [["Member", "Program"]] * 2
    assert any(line.startswith("  tools-core    tools    ask") for line in lines)


def test_the_notice_is_once_and_first() -> None:
    text = _text(requests=(_request(),), rejected=(_rejected(),))

    assert text.count(QUOTED_DATA_NOTICE) == 1
    assert _headings(text) == [
        QUOTED_DATA_NOTICE,
        NOTHING_NEEDS_YOU,
        "Requests: program trading",
        "Rejected calls: program trading",
    ]


def test_the_message_sections_follow_what_this_call_closed() -> None:
    closed = ClosedNowEntry(
        programs=("trading",),
        member=MEMBER,
        run_id="run-1",
        paused_at="2026-11-14T06:48:00+00:00",
        question="Which limit?",
        closed_reason=ClosedReason.RUN_MOVED_ON,
        closed_detail="completed",
    )

    headings = _headings(_text(requests=(_request(),), closed_now=(closed,)))

    assert headings.index("Closed by this check: program trading") < headings.index(
        "Requests: program trading"
    )


def test_long_prose_is_cut_inside_the_line_width_and_says_where_it_is_whole() -> None:
    long = "x" * 300
    text = _text(
        requests=(_request(subject=long),),
        rejected=(
            RejectedCall(
                operation="send",
                code="malformed",
                to_ref=None,
                message_id=None,
                parent_id=None,
                detail=long,
                created_at=NOW,
            ),
        ),
    )

    lines = text.splitlines()
    assert max(len(line) for line in lines) <= COLUMNS
    cut_rows = [number for number, line in enumerate(lines) if line.endswith("x…")]
    assert len(cut_rows) == 2
    assert [lines[number + 1] for number in cut_rows] == [f"  {CUT_TEXT_NOTE}"] * 2
    assert len(QUOTED_DATA_NOTICE) <= COLUMNS


def test_nothing_cut_means_no_line_about_cut_text() -> None:
    assert CUT_TEXT_NOTE not in _text(requests=(_request(),), rejected=(_rejected(),))
