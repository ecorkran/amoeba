"""``amoeba said`` (slice 271, D4): each form's output and exit code, and which form
asks ``cf``."""

from __future__ import annotations

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cf_fixtures import DEFAULT_WORKTREE, fake_cf_run, write_fake_cf

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.main import main
from amoeba.config.home import state_layout
from amoeba.operations.here import gather_caller
from amoeba.operations.here_document import HereCaller
from amoeba.operations.local_store import open_state_store
from amoeba.store.said import NewSaid, record_said

SESSION = "session-1"


def _project_id() -> str:
    here = gather_caller(Path.cwd(), fake_cf_run(DEFAULT_WORKTREE))
    assert isinstance(here, HereCaller)
    return here.project_id


def _seed(entry: str, *, expired: bool = False, question: str | None = None) -> int:
    now = datetime.now(UTC)
    new = NewSaid(
        session_id=SESSION,
        entry_uuid=entry,
        project_id=_project_id(),
        directory="/repo",
        text=f"words of {entry}",
        text_cut=False,
        question=question,
        question_cut=False,
    )
    expires_at = now - timedelta(seconds=1) if expired else now + timedelta(days=1)
    with open_state_store(state_layout()) as store, store.write() as transaction:
        return record_said(transaction, new, now=now, expires_at=expires_at)


def _cf_on_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, fixture: str | None
) -> None:
    write_fake_cf(tmp_path / "bin", fixture)
    path = f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}"
    monkeypatch.setenv("PATH", path)


def test_a_number_prints_the_record_and_exits_zero(
    capsys: pytest.CaptureFixture[str],
) -> None:
    number = _seed("e1", question="Merge it now?")

    assert main(["said", str(number)]) == EXIT_OK

    out = capsys.readouterr().out
    assert out.startswith(f"said {number}   ")
    assert "  Merge it now?\n" in out
    assert out.endswith("The user said:\n  words of e1\n")


def test_json_holds_the_outcome_the_notice_and_the_record(
    capsys: pytest.CaptureFixture[str],
) -> None:
    number = _seed("e1")

    assert main(["said", str(number), "-j"]) == EXIT_OK

    result = json.loads(capsys.readouterr().out)
    assert sorted(result) == [
        "notice",
        "number",
        "outcome",
        "problems",
        "record",
        "records",
        "rejection",
    ]
    assert result["outcome"] == "shown"
    assert result["record"]["text"] == "words of e1"
    assert "owner_id" not in result["record"]


def test_a_session_lists_with_cf_failing_and_never_asks_it(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    number = _seed("e1")
    called = tmp_path / "cf-was-called"
    script = write_fake_cf(tmp_path / "bin", None)
    script.write_text(f"#!/bin/sh\ntouch '{called}'\nexit 1\n", encoding="utf-8")
    path = f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}"
    monkeypatch.setenv("PATH", path)

    assert main(["said", "--session", SESSION]) == EXIT_OK
    assert main(["said", str(number)]) == EXIT_OK

    assert "words of e1" in capsys.readouterr().out
    assert not called.exists()


def test_the_bare_form_lists_this_repos_records(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _seed("e1")
    _cf_on_path(monkeypatch, tmp_path, DEFAULT_WORKTREE)

    assert main(["said"]) == EXIT_OK

    assert "words of e1" in capsys.readouterr().out


def test_the_bare_form_outside_a_project_is_refused(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["said"]) == EXIT_REJECTED

    assert "rejected: not_a_project: " in capsys.readouterr().out


def test_an_expired_number_exits_one(capsys: pytest.CaptureFixture[str]) -> None:
    number = _seed("e1", expired=True)

    assert main(["said", str(number)]) == EXIT_REJECTED

    assert f"said {number} has expired" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("arguments", "code"),
    [
        (["999"], "no_such_record"),
        (["0"], "malformed"),
        (["1", "--session", SESSION], "malformed"),
        (["--session", "not a session"], "malformed"),
    ],
)
def test_a_refusal_exits_one_naming_its_code(
    arguments: list[str], code: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["said", *arguments]) == EXIT_REJECTED

    assert f"rejected: {code}" in capsys.readouterr().out


def test_a_number_that_is_no_integer_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as raised:
        main(["said", "first"])

    assert raised.value.code == 2
