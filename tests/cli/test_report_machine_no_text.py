"""No text of a rules file leaves its machine (slice 385, D4).

A marker stands in every place a report could take text from. After a whole report
through the door it is in no request, in no row of the hub's store and in no file the
command or the hub wrote.
"""

from __future__ import annotations

import sqlite3
import subprocess
from collections.abc import Iterator
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from typing import Any, Final, cast

import pytest
from committed_files.rules_reads_support import build_repo
from store.table_dump import dump_tables

from amoeba.cli import report_machine_command
from amoeba.cli.exit_codes import EXIT_OK
from amoeba.client import call as client_call
from amoeba.config.home import StateLayout
from amoeba.operations.deps import Deps
from amoeba.wiring import default_deps
from cli.report_rules_support import JOINED, ReportingMachine, reporting_machine

MARKER: Final = "zebra-crossing"
#: The one word of a file a report may hold: an import that names no file (D4).
MISSING_IMPORT: Final = "@gone.md"
#: The file whose ``git show`` fails after printing part of it.
FAILING_FILE: Final = "HALF.md"
GIT_FAILURE: Final = "fatal: unable to read the object"


@pytest.fixture
def machine(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[ReportingMachine]:
    homes = tmp_path / "homes"
    homes.mkdir()
    with reporting_machine(JOINED, homes, monkeypatch) as reporting:
        yield reporting


def _run_failing_half_way(
    argv: list[str], **options: Any
) -> subprocess.CompletedProcess[str]:
    """``subprocess.run``, but a read of ``HALF.md`` prints its text and fails."""
    done = cast("subprocess.CompletedProcess[str]", subprocess.run(argv, **options))
    if "show" in argv and argv[-1].endswith(FAILING_FILE):
        assert MARKER in done.stdout, "the call printed the file"
        return subprocess.CompletedProcess(argv, 128, done.stdout, GIT_FAILURE)
    return done


def _files_holding(marker: str, directory: Path) -> list[Path]:
    return [
        path
        for path in directory.rglob("*")
        if path.is_file() and marker.encode() in path.read_bytes()
    ]


def test_the_marker_is_in_no_request_no_row_and_no_file(
    machine: ReportingMachine,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    repos = tmp_path / "repos"
    listed = {
        "rules/style.md": f"# Style {MARKER}\n",
        "CLAUDE.md": f"# Rules {MARKER}\n\n@rules/style.md\n",
    }
    machine.checkout(build_repo(repos / "listed", listed), "CLAUDE.md")
    half = {FAILING_FILE: f"# Rules {MARKER}\n"}
    machine.checkout(build_repo(repos / "half", half), FAILING_FILE)
    lost = {"CLAUDE.md": f"# Rules\n\n{MARKER} {MISSING_IMPORT} {MARKER}\n"}
    machine.checkout(build_repo(repos / "lost", lost), "CLAUDE.md")
    machine.claim()
    bodies: list[bytes] = []
    attempt = client_call._attempt  # pyright: ignore[reportPrivateUsage]

    def recorded(address: str, context: Any, path: str, body: bytes, *rest: Any) -> Any:
        bodies.append(path.encode() + body)
        return attempt(address, context, path, body, *rest)

    def deps(layout: StateLayout) -> Deps:
        return replace(default_deps(layout), cf_run=_run_failing_half_way)

    monkeypatch.setattr(client_call, "_attempt", recorded)
    monkeypatch.setattr(report_machine_command, "default_deps", deps)

    assert machine.report() == EXIT_OK

    document = machine.rules()
    assert document is not None
    whole, failed, missing = document.checkouts
    assert [file.path for file in whole.files] == ["CLAUDE.md", "rules/style.md"]
    assert failed.problem is not None
    assert GIT_FAILURE in failed.problem
    assert missing.problem == f"import {MISSING_IMPORT} in CLAUDE.md matches no file"

    assert any(b"machine_rules" in body for body in bodies)
    assert not [body for body in bodies if MARKER.encode() in body]
    assert machine.hub is not None
    with closing(sqlite3.connect(machine.hub.layout.store_path)) as connection:
        rows = dump_tables(connection)
    assert MARKER not in repr(rows)
    output = capsys.readouterr()
    assert MARKER not in output.out + output.err
    assert _files_holding(MARKER, tmp_path / "homes") == []
    assert _files_holding(MARKER, repos), "the check finds the marker where it is"
