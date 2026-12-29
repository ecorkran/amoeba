"""Slice 269's Verification Walkthrough through the real ``amoeba`` script, in the home
of ``readable_home``. Step 7 is the slice's latency check."""

from __future__ import annotations

import os
import subprocess
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Final

import pytest
from cf_routing import routed_get_calls
from readable_home import (
    BEHIND_CLIENT_VERSION,
    CURRENT_CLIENT_VERSION,
    DATA,
    LINT,
    MEMBER_NAMES,
    TRADING,
    UI,
    UNPLACED_RUN,
    ReadableHome,
    build_home,
)

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.wire.protocol import UPGRADE_COMMAND
from amoeba.wire.times import DOOR_VERSION
from cli.cli_support import result_of, run_amoeba

#: What step 7 delays each ``cf get`` and the ``sq`` listing by.
STUB_DELAY_SECONDS: Final = 2.0
#: The listing and the first lookup overlap, then the other lookups run together: two
#: delays and the process start-up. One call after another would take five delays.
#: The bound sits halfway, so a slow start-up on a CI runner does not fail it.
STATUS_BOUND_SECONDS: Final = 3.5 * STUB_DELAY_SECONDS
ESCAPE: Final = "\x1b"
#: The character of the rule under a table's header (D1).
RULE_CHARACTER: Final = "─"
TRADING_MEMBERS: Final = (MEMBER_NAMES[DATA], MEMBER_NAMES[UI])
ALL_MEMBERS: Final = (*TRADING_MEMBERS, MEMBER_NAMES[LINT])


@pytest.fixture
def home(tmp_path: Path) -> ReadableHome:
    return build_home(tmp_path, Path(os.environ["AMOEBA_HOME"]))


def _run(
    home: ReadableHome,
    *arguments: str,
    directory: Path | None = None,
    delay_seconds: float = 0.0,
) -> subprocess.CompletedProcess[str]:
    """``amoeba`` run from ``directory`` (default: ``data``'s checkout)."""
    completed = run_amoeba(
        home.root,
        *arguments,
        routing=home.projects(),
        listing=home.listing(delay_seconds=delay_seconds),
        cwd=home.checkout(DATA) if directory is None else directory,
        cf_delay_seconds=delay_seconds,
    )
    assert completed.returncode == EXIT_OK, completed.stderr
    return completed


def _table_rows(lines: Sequence[str], title: str, headers: str) -> list[str]:
    """The rows of the table under ``title``, after checking its header and rule.

    ``headers`` is the header row's words. A row ends where the two-space indent does or
    where an under-table line starts, so a caller takes as many as it expects.
    """
    start = lines.index(title)
    assert lines[start + 1].split() == headers.split()
    assert set(lines[start + 2]) == {" ", RULE_CHARACTER}
    rows: list[str] = []
    for line in lines[start + 3 :]:
        if not line.startswith("  "):
            break
        rows.append(line)
    return rows


def _first_cells(rows: Sequence[str], count: int) -> list[str]:
    return [row.split()[0] for row in rows[:count]]


def test_step_1_status_tables_the_sessions_and_says_how_to_upgrade(
    home: ReadableHome,
) -> None:
    lines = _run(home, "status").stdout.splitlines()

    assert lines[0] == (f"Here: {MEMBER_NAMES[DATA]}, a member of program {TRADING}")
    rows = _table_rows(
        lines,
        f"Live sessions: program {TRADING}",
        "Member State Client Machine Up Last beat Push Version Doing Directory",
    )
    sessions = {row.split()[0]: row for row in rows[: len(TRADING_MEMBERS)]}
    assert set(sessions) == set(TRADING_MEMBERS)
    assert f"{BEHIND_CLIENT_VERSION} behind" in sessions[MEMBER_NAMES[DATA]]
    assert CURRENT_CLIENT_VERSION in sessions[MEMBER_NAMES[UI]]
    assert "behind" not in sessions[MEMBER_NAMES[UI]]
    assert rows[len(TRADING_MEMBERS) :] == [
        f"  Behind the hub's door {DOOR_VERSION}. Upgrade, then restart the sessions "
        f"marked: {UPGRADE_COMMAND}"
    ]
    assert not any(line.startswith("Behind the hub") for line in lines)


def test_step_2_piped_status_has_no_escapes(home: ReadableHome) -> None:
    assert ESCAPE not in _run(home, "status").stdout


def test_step_3_status_all_tables_the_runs_with_no_entry(
    home: ReadableHome,
) -> None:
    lines = _run(home, "status", "--all").stdout.splitlines()

    # The waiting question's run and the run with no member have entries instead.
    needs = lines[lines.index(f"Needs you: program {TRADING}") + 1 :]
    entered = [line.split(" · ")[-1] for line in needs if " · on " in line]
    assert entered == ["run-waiting", UNPLACED_RUN]
    others = _table_rows(
        lines, f"Other runs: program {TRADING}", "Member Run Pipeline Status Pause"
    )
    assert [row.split()[:2] for row in others] == [
        [MEMBER_NAMES[DATA], "run-data"],
        [MEMBER_NAMES[UI], "run-ui"],
    ]


def test_step_3_status_all_has_the_json_of_status(home: ReadableHome) -> None:
    plain = _run(home, "status", "-j").stdout

    assert _run(home, "status", "--all", "-j").stdout == plain


def test_step_4_list_in_a_member_checkout_lists_every_member_its_program_first(
    home: ReadableHome,
) -> None:
    lines = _run(home, "list").stdout.splitlines()

    rows = _table_rows(
        lines, "Members: every program", "Member Programs Rules Machines Path"
    )
    assert _first_cells(rows, len(TRADING_MEMBERS)) == list(TRADING_MEMBERS)
    assert sum("(here)" in row for row in rows) == 1
    assert MEMBER_NAMES[LINT] in "\n".join(rows)


def test_step_4_list_outside_any_project_lists_every_member(
    home: ReadableHome,
) -> None:
    lines = _run(home, "list", directory=home.elsewhere).stdout.splitlines()

    rows = _table_rows(
        lines, "Members: every program", "Member Programs Rules Machines Path"
    )
    members = [cell for cell in _first_cells(rows, len(rows)) if cell in ALL_MEMBERS]
    assert sorted(members) == sorted(ALL_MEMBERS)


@pytest.mark.parametrize(
    ("flags", "keys"),
    [
        ((), ["here", "here_id", "members", "outcome", "programs"]),
        (("--all",), ["here", "here_id", "members", "outcome", "programs", "settled"]),
    ],
)
def test_step_5_the_list_document_keys(
    home: ReadableHome, flags: tuple[str, ...], keys: list[str]
) -> None:
    document = result_of(_run(home, "list", *flags, "-j"))

    assert sorted(document) == keys


@pytest.mark.parametrize(
    ("subject", "title", "headers"),
    [
        ("members", "Members", "Member Programs Rules Machines Path"),
        ("programs", "Programs", "Program Members Concept"),
        ("dependencies", "Dependencies", "Provider Consumer Consumed"),
        ("standing", "Standing answers", "# Reach Given Text"),
    ],
)
def test_step_6_each_subject_is_a_table(
    home: ReadableHome, subject: str, title: str, headers: str
) -> None:
    lines = _run(home, "list", subject).stdout.splitlines()

    assert _table_rows(lines, f"{title}: every program", headers)


def test_step_7_status_runs_its_calls_together_and_asks_each_directory_once(
    home: ReadableHome,
) -> None:
    started = time.monotonic()

    _run(home, "status", delay_seconds=STUB_DELAY_SECONDS)

    assert time.monotonic() - started < STATUS_BOUND_SECONDS
    asked = routed_get_calls(home.bin_dir)
    assert sorted(asked) == sorted(
        str(home.checkout(member)) for member in MEMBER_NAMES
    )


@pytest.mark.parametrize(
    ("command", "usage", "has_commands"),
    [
        ((), "Usage: amoeba [options] [command]", True),
        (("list",), "Usage: amoeba list [options]", False),
        (("hub",), "Usage: amoeba hub [options] [command]", True),
    ],
)
def test_step_8_help_is_in_cf_layout(
    home: ReadableHome,
    command: tuple[str, ...],
    usage: str,
    has_commands: bool,
) -> None:
    lines = _run(home, *command, "--help").stdout.splitlines()

    assert lines[0].startswith(usage)
    assert lines[1] == ""
    assert lines[2] and not lines[2].endswith(":")  # the description
    assert "Options:" in lines
    assert ("Commands:" in lines) is has_commands
