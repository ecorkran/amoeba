"""The client a process was started by (slice 381, D2), on captured ``ps`` output."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from ps_fakes import CLIENT_PID, fake_ps, ps_printing

from amoeba.operations.client_process import (
    PS_COMMAND,
    PS_TIMEOUT_SECONDS,
    ClientProcessMissing,
    find_client_process,
    nearest_client,
    parse_ps,
)

FIXTURES = Path(__file__).parents[1] / "fixtures" / "ps"


@pytest.mark.parametrize(
    ("name", "start_pid", "client_pid"),
    [
        ("macos.txt", 61637, 56805),
        ("linux.txt", 3605145, 3605127),
        # The inner ``claude -p``, never the session whose shell started it.
        ("macos_nested_claude.txt", 61637, 70002),
    ],
)
def test_the_nearest_client_is_found_on_captured_output(
    name: str, start_pid: int, client_pid: int
) -> None:
    table = parse_ps((FIXTURES / name).read_text(encoding="utf-8"))

    assert nearest_client(table, start_pid) == client_pid


@pytest.mark.parametrize(
    "shell", ["-zsh", "-bash", "/bin/zsh", "sh", "/opt/homebrew/bin/uv"]
)
def test_a_starter_program_is_skipped_however_ps_names_it(shell: str) -> None:
    table = parse_ps(f"  30    20 python\n  20    10 {shell}\n  10     1 claude\n")

    assert nearest_client(table, 30) == 10


def test_a_program_path_with_spaces_keeps_its_last_part() -> None:
    table = parse_ps("10 1 /Applications/Some App.app/Contents/MacOS/Some App\n")

    assert table == {10: (1, "Some App")}


@pytest.mark.parametrize(
    "text",
    [
        "30 20 python\n20 1 zsh\n",  # only shells up to the first process
        "30 20 python\n",  # the parent is not in the table
        "30 20 python\n20 30 zsh\n",  # a loop
        "31 20 python\n",  # the process itself is not in the table
        "PID PPID COMM\nnot a line\n\n",
    ],
)
def test_a_walk_that_meets_no_client_finds_none(text: str) -> None:
    assert nearest_client(parse_ps(text), 30) is None


def test_the_walk_starts_from_this_process_with_one_bounded_ps() -> None:
    calls: list[tuple[list[str], object]] = []
    answer = fake_ps()

    def runner(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append((argv, kwargs["timeout"]))
        return answer(argv, **kwargs)

    assert find_client_process(runner) == CLIENT_PID
    assert calls == [(list(PS_COMMAND), PS_TIMEOUT_SECONDS)]


def _raises(error: Exception) -> Callable[..., subprocess.CompletedProcess[str]]:
    def run(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        raise error

    return run


@pytest.mark.parametrize(
    ("runner", "reason"),
    [
        (_raises(subprocess.TimeoutExpired(list(PS_COMMAND), 2)), "ps failed"),
        (_raises(FileNotFoundError("no ps")), "ps failed"),
        (ps_printing("", returncode=1), "ps exited 1"),
        (ps_printing(""), "no client"),
    ],
)
def test_a_ps_that_gives_no_client_is_a_reason_never_an_exception(
    runner: Callable[..., subprocess.CompletedProcess[str]], reason: str
) -> None:
    found = find_client_process(runner)

    assert isinstance(found, ClientProcessMissing)
    assert reason in found.reason
    assert "\n" not in found.reason


def test_the_real_ps_lists_this_process() -> None:
    printed = subprocess.run(
        list(PS_COMMAND), capture_output=True, text=True, check=True
    ).stdout

    assert parse_ps(printed)[os.getpid()][0] == os.getppid()
