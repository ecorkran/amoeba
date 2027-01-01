"""``amoeba answer`` and ``amoeba dismiss`` for a case: the arguments, the request they
build, and the text and exit code of a real call (slice 324, D4, D5)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest
from store.case_support import case_row, insert_case_row
from store.mandate_support import another, given, held
from store.question_support import MEMBER_ID, seed_members
from store_open import open_local_store

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED, EXIT_USAGE
from amoeba.cli.main import main
from amoeba.cli.parser import build_parser
from amoeba.cli.registration_questions import (
    answer_document,
    check_question_usage,
    dismiss_document,
)
from amoeba.config.home import store_path
from amoeba.store.case_values import CaseNeeds, CaseState
from cli.cli_support import write_config

PAUSED_AT = "2026-11-10T09:00:00+00:00"
FAR_AWAY = "2099-01-01T00:00:00Z"
RECOMMENDED = "Use the new layout."


@pytest.mark.parametrize(
    ("words", "document"),
    [
        (["case:12", "--text", "Teal."], {"case": 12, "text": "Teal."}),
        (["case:12", "--recommended"], {"case": 12, "recommended": True}),
        (["run-1", "--text", "Teal."], {"run_id": "run-1", "text": "Teal."}),
        (
            ["run-1", "--paused-at", PAUSED_AT, "--text", "Teal."],
            {"run_id": "run-1", "paused_at": PAUSED_AT, "text": "Teal."},
        ),
    ],
)
def test_the_request_of_an_answer(
    words: list[str], document: dict[str, object]
) -> None:
    arguments = build_parser().parse_args(["answer", *words])
    check_question_usage(arguments)

    assert answer_document(arguments) == document


@pytest.mark.parametrize(
    ("words", "document"),
    [
        (["case:12"], {"case": 12}),
        (["case:12", "--reason", "old"], {"case": 12, "reason": "old"}),
        (["run-1", "--reason", "old"], {"run_id": "run-1", "reason": "old"}),
    ],
)
def test_the_request_of_a_dismissal(
    words: list[str], document: dict[str, object]
) -> None:
    arguments = build_parser().parse_args(["dismiss", *words])
    check_question_usage(arguments)

    assert dismiss_document(arguments) == document


@pytest.mark.parametrize(
    ("words", "says"),
    [
        (["answer", "run-1"], "the following arguments are required: --text"),
        (["dismiss", "run-1"], "the following arguments are required: --reason"),
        (["answer", "case:12"], "exactly one"),
        (["answer", "case:12", "--text", "a", "--recommended"], "exactly one"),
        (["answer", "run-1", "--recommended"], "not with a run"),
        (["answer", "case:twelve", "--text", "a"], "a number from 1 up"),
        (["dismiss", "case:0"], "a number from 1 up"),
        (["dismiss", "case:12", "--paused-at", PAUSED_AT], "not with a case"),
    ],
)
def test_a_usage_error_names_its_command_and_exits_two(
    capsys: pytest.CaptureFixture[str], words: list[str], says: str
) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(words)

    printed = capsys.readouterr()
    assert (stopped.value.code, printed.out) == (EXIT_USAGE, "")
    assert f"Usage: amoeba {words[0]} " in printed.err
    assert says in printed.err


def _case() -> int:
    """A case that waits on the user, whose session is not running."""
    write_config()
    with open_local_store(store_path()) as store:
        seed_members(store)
        with store.write() as transaction:
            row = case_row(
                CaseState.FOR_PM,
                member_id=None,
                closes_at=FAR_AWAY,
                expires_at=FAR_AWAY,
                needs=CaseNeeds.DECISION.value,
                recommendation=RECOMMENDED,
            )
            return insert_case_row(transaction, row)


def test_an_answer_says_who_was_told_and_what_it_does_not_allow(
    capsys: pytest.CaptureFixture[str],
) -> None:
    number = _case()

    assert main(["answer", f"case:{number}", "--recommended"]) == EXIT_OK

    assert capsys.readouterr().out == (
        "recorded\n"
        f"  case: {number}\n"
        f"  answer: Do what Amoeba recommends: {RECOMMENDED}\n"
        "  told: nobody: the session that asked is not running\n"
        "  an answer from a terminal allows no guarded action, such as a release or a\n"
        "  deletion: give that answer on the page\n"
        "    amoeba view\n"
    )
    assert main(["answer", f"case:{number}", "--text", "a"]) == EXIT_REJECTED
    assert capsys.readouterr().out.startswith("rejected: not_open: ")
    assert main(["answer", "case:99", "--text", "a"]) == EXIT_REJECTED
    assert capsys.readouterr().out.startswith("rejected: no_such_case: ")


def test_a_dismissal_says_that_the_session_stays_listed(
    capsys: pytest.CaptureFixture[str],
) -> None:
    number = _case()

    assert main(["dismiss", f"case:{number}", "--reason", "old\x1b[2J"]) == EXIT_OK
    assert capsys.readouterr().out == (
        f"dismissed: case {number}\n"
        "  closed: dismissed\n"
        "  detail: old\\x1b[2J\n"
        "  its session stays listed while it waits\n"
    )

    assert main(["dismiss", f"case:{number}", "-j"]) == EXIT_OK
    result = json.loads(capsys.readouterr().out)
    assert result["outcome"] == "unchanged"
    assert result["case"] == {
        "number": number,
        "closed": "dismissed",
        "words": "old\x1b[2J",
    }


def test_a_held_mandate_is_neither_answered_nor_dismissed_at_a_terminal(
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_config()
    with open_local_store(store_path()) as store:
        seed_members(store)
        now = datetime.now(UTC)
        closes_at = now + timedelta(days=1)
        with store.write() as transaction:
            mandate = given(
                transaction, another(member_id=MEMBER_ID), now=now, closes_at=closes_at
            )
            number = held(transaction, mandate, now=now, closes_at=closes_at)

    for words in (["--recommended"], ["--text", "Go on."]):
        assert main(["answer", f"case:{number}", *words]) == EXIT_REJECTED
        refused = " ".join(capsys.readouterr().out.split())
        assert refused.startswith("rejected: page_only: only you can answer it")
        assert "`amoeba view`" in refused
        assert "`amoeba carry-stop 1`" in refused
    assert main(["dismiss", f"case:{number}"]) == EXIT_REJECTED
    refused = " ".join(capsys.readouterr().out.split())
    assert refused.startswith("rejected: mandate_waits: mandate 1 waits for case")
    assert "`amoeba carry-stop 1`" in refused
