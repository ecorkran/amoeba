"""The text of ``said`` (slice 271, D4)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

from amoeba.cli.render.said import render_said
from amoeba.cli.render.text import COLUMNS
from amoeba.operations.said_models import (
    SaidOutcome,
    SaidRecordView,
    SaidRejection,
    SaidResult,
)

WRITTEN = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)
SESSION = "fbb89feb-49f2-425a-b401-78ecbe453ae9"


def _record(number: int = 412, **changes: object) -> SaidRecordView:
    values: dict[str, object] = {
        "id": number,
        "source": "session",
        "session_id": SESSION,
        "entry_uuid": "entry-1",
        "machine": "laptop",
        "project_id": "amoeba",
        "directory": "/repos/amoeba",
        "text": "merge it now",
        "text_cut": False,
        "question": "Merge 267 now, or hold it?",
        "question_cut": False,
        "written_at": WRITTEN,
        "expires_at": WRITTEN + timedelta(days=30),
    }
    return SaidRecordView.model_validate(values | changes)


def _shown(record: SaidRecordView) -> str:
    return render_said(
        SaidResult(outcome=SaidOutcome.SHOWN, number=record.id, record=record)
    )


def test_one_record_is_shown_with_the_question_as_the_agents() -> None:
    assert _shown(_record()) == (
        "said 412   2026-12-14 13:55 UTC   laptop   amoeba   /repos/amoeba\n"
        f"session  {SESSION}\n"
        "\n"
        "The agent had said or asked:\n"
        "  Merge 267 now, or hold it?\n"
        "\n"
        "The user said:\n"
        "  merge it now\n"
    )


def test_the_time_is_shown_in_utc() -> None:
    ahead = WRITTEN.astimezone(timezone(timedelta(hours=2)))

    assert "2026-12-14 13:55 UTC" in _shown(_record(written_at=ahead))


def test_cut_words_and_a_cut_question_say_so_and_are_wrapped_in_full() -> None:
    words = " ".join(["word"] * 60)

    said = _shown(
        _record(text=words, text_cut=True, question="or hold it?", question_cut=True)
    )

    assert "(end, cut to 2,000 characters):\n  ... or hold it?\n" in said
    assert "The user said (cut at 4,000 characters):\n" in said
    assert said.split("characters):\n")[-1].split() == words.split()
    assert all(len(line) <= COLUMNS for line in said.split("\n")[2:])


def test_a_first_message_says_the_agent_had_said_nothing() -> None:
    said = _shown(_record(question=None, project_id=None))

    assert (
        "The agent had said: (nothing; this was the first message of the session)\n"
        in said
    )
    assert "laptop   —   /repos/amoeba" in said


def _page_record(**changes: object) -> SaidRecordView:
    nowhere = dict.fromkeys(("session_id", "machine", "project_id", "directory"))
    return _record(412, **({"source": "page"} | nowhere | changes))


def test_a_record_of_the_page_says_so_in_place_of_a_session() -> None:
    assert _shown(_page_record(question="now or Friday?", text="Friday")) == (
        "said 412   2026-12-14 13:55 UTC   typed on Amoeba's page\n"
        "\n"
        "The agent had said or asked:\n"
        "  now or Friday?\n"
        "\n"
        "The user said:\n"
        "  Friday\n"
    )


def test_a_record_of_the_page_with_no_question_is_no_first_message() -> None:
    said = _shown(_page_record(question=None))

    assert "\n\nIt answers no question of an agent's.\n\n" in said
    assert "first message" not in said


def test_control_characters_are_written_out() -> None:
    said = _shown(_page_record(text="Fri\x1b[2Jday", question="now\x07?"))

    assert "  Fri\\x1b[2Jday\n" in said and "  now\\x07?\n" in said
    assert "\x1b" not in said and "\x07" not in said


def test_a_list_cuts_each_row_to_the_line() -> None:
    long = "first line\nsecond " + "x" * 200

    said = render_said(
        SaidResult(
            outcome=SaidOutcome.LISTED,
            records=(_record(412), _record(409, text=long)),
        )
    )

    lines = said.rstrip("\n").split("\n")
    assert lines[0].split() == ["#", "when", "(UTC)", "session", "the", "user", "said"]
    assert lines[2].split()[:4] == ["412", "2026-12-14", "13:55", "fbb89feb"]
    assert lines[2].endswith("merge it now")
    assert "first line second xxx" in lines[3]
    assert lines[3].endswith("…")
    assert all(len(line) <= COLUMNS for line in lines)


def test_an_empty_list_says_so() -> None:
    assert render_said(SaidResult(outcome=SaidOutcome.LISTED)) == "no records\n"


def test_an_expired_number() -> None:
    result = SaidResult(outcome=SaidOutcome.EXPIRED, number=7)

    assert render_said(result) == (
        "said 7 has expired: records are deleted when their keep time ends\n"
    )


def test_a_refusal_names_its_code() -> None:
    result = SaidResult(
        outcome=SaidOutcome.REJECTED,
        rejection=SaidRejection.NO_SUCH_RECORD,
        number=9,
        problems=("no record has the number 9",),
    )

    assert render_said(result) == (
        "rejected: no_such_record: no record has the number 9\n"
    )
