"""Run the real ``amoeba`` script with a fake ``cf`` and ``sq`` first on ``PATH``.

Shared by the ``add``, ``rm`` and ``list`` CLI tests. ``cf get`` replays a recording
and ``cf list projects`` replays the real recording; ``HOME`` is a temporary directory
so no real Squadron run file is read. ``AMOEBA_HOME`` is the autouse temporary home.
"""

from __future__ import annotations

import json
import os
import pty
import shutil
import sqlite3
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from threading import Thread
from typing import Any

import yaml
from cf_fixtures import (
    DEFAULT_WORKTREE,
    fixture_document,
    write_fake_cf,
    write_fake_cf_with_projects,
)
from cf_routing import RoutedProject, write_routing_cf
from fake_sq import (
    RUN_FILE,
    SQUADRON_FIXTURES,
    FakeListing,
    recorded_listing,
    write_fake_sq,
)
from live_environment import process_environment
from process_containment import contained_popen
from user_configs import example_config_text

from amoeba.config.home import config_path, store_path

AMOEBA = Path(sys.executable).with_name("amoeba")
RUN_TIMEOUT_SECONDS = 60
TERMINAL_READ_BYTES = 65536
SYSTEM_PATH = "/usr/bin:/bin"
#: The id and name of the project the default recording is in.
PROJECT_ID: str = fixture_document(DEFAULT_WORKTREE)["id"]
PROJECT_NAME: str = fixture_document(DEFAULT_WORKTREE)["name"]
PROJECT_PATH: str = fixture_document(DEFAULT_WORKTREE)["projectPath"]


def write_config(text: str | None = None) -> None:
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(
        example_config_text() if text is None else text, encoding="utf-8"
    )


def request_file(tmp_path: Path, document: object) -> Path:
    path = tmp_path / "request.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    return path


def registered_member_id() -> str:
    """The id of the one member the CLI registered: its own, not Context Forge's
    (261 D1)."""
    with sqlite3.connect(store_path()) as connection:
        row = connection.execute("SELECT project_id FROM members").fetchone()
    return str(row[0])


def write_origin_free_git(bin_dir: Path) -> None:
    """A ``git`` on ``PATH`` that says every repo has no ``origin`` remote and runs the
    real ``git`` for anything else.

    The recorded Context Forge project path is a real directory on a developer's
    machine, so ``add`` would otherwise record that checkout's real remote (261 D3).
    """
    real = shutil.which("git")
    if real is None:
        raise AssertionError("git is not installed")
    script = bin_dir / "git"
    script.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "remote" ]; then echo "error: No such remote" >&2; exit 2; fi\n'
        f'exec "{real}" "$@"\n',
        encoding="utf-8",
    )
    script.chmod(0o755)


def _collect_terminal(reader: int, chunks: list[bytes]) -> None:
    """Read the terminal until its last writer is gone.

    Read while the child runs: macOS holds a process in exit until the terminal it
    wrote to has been read.
    """
    while True:
        try:
            chunk = os.read(reader, TERMINAL_READ_BYTES)
        except OSError:
            # Linux reports a terminal with no writer left as an error, not as an end.
            return
        if not chunk:
            return
        chunks.append(chunk)


def _communicate_at_terminal(
    child: subprocess.Popen[Any], stdin: bytes | None, terminal: tuple[int, int]
) -> tuple[bytes, bytes]:
    """The child's stdout, and what it wrote to the terminal with plain newlines."""
    reader, writer = terminal
    os.close(writer)  # the child holds the only writing end now
    chunks: list[bytes] = []
    collector = Thread(target=_collect_terminal, args=(reader, chunks))
    collector.start()
    stdout, _ = child.communicate(stdin, timeout=RUN_TIMEOUT_SECONDS)
    collector.join(RUN_TIMEOUT_SECONDS)
    os.close(reader)
    return stdout, b"".join(chunks).replace(b"\r\n", b"\n")


def run_amoeba(  # noqa: PLR0913 - the fakes a subprocess run can be given
    tmp_path: Path,
    *arguments: str,
    stdin: bytes | None = None,
    cf_fixture: str | None = DEFAULT_WORKTREE,
    projects: bool = True,
    listing: FakeListing | None = None,
    as_json: bool = False,
    cwd: Path | None = None,
    routing: Sequence[RoutedProject] | None = None,
    real_git: bool = False,
    stderr_terminal: bool = False,
    cf_delay_seconds: float = 0.0,
) -> subprocess.CompletedProcess[str]:
    """Run ``amoeba``; ``as_json`` adds ``-j`` after the command name.

    ``cwd`` is the working directory (default ``tmp_path``). ``real_git`` runs the
    real ``git`` for ``origin`` too (the default says no repo has one). ``routing``
    replaces the recorded ``cf`` with one that knows those projects, for a test that
    needs several members. ``stderr_terminal`` gives the command a terminal for
    stderr, as when a person runs it; the default is a pipe, as when a hook does.
    ``cf_delay_seconds`` slows each ``cf get`` of the ``routing`` script.
    """
    if as_json and arguments and not arguments[0].startswith("-"):
        arguments = (arguments[0], "-j", *arguments[1:])
    bin_dir = tmp_path / "bin"
    if routing is not None:
        write_routing_cf(bin_dir, routing, delay_seconds=cf_delay_seconds)
    elif projects and cf_fixture is not None:
        write_fake_cf_with_projects(bin_dir, cf_fixture)
    else:
        write_fake_cf(bin_dir, cf_fixture)
    if not real_git:
        write_origin_free_git(bin_dir)
    write_fake_sq(
        bin_dir,
        waits={},
        run_exit_code=0,
        run_stderr="",
        runs_list=recorded_listing() if listing is None else listing,
    )
    home = tmp_path / "home"
    runs = home / ".config" / "squadron" / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    shutil.copy(SQUADRON_FIXTURES / RUN_FILE, runs / "any-run.json")
    environment = process_environment(
        os.environ,
        PATH=f"{bin_dir}{os.pathsep}{SYSTEM_PATH}",
        HOME=str(home),
        AMOEBA_HOME=os.environ["AMOEBA_HOME"],
    )
    terminal = pty.openpty() if stderr_terminal else None
    child = contained_popen(
        [str(AMOEBA), *arguments],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE if terminal is None else terminal[1],
        cwd=tmp_path if cwd is None else cwd,
        env=environment,
    )
    if terminal is None:
        stdout, stderr = child.communicate(stdin, timeout=RUN_TIMEOUT_SECONDS)
    else:
        stdout, stderr = _communicate_at_terminal(child, stdin, terminal)
    return subprocess.CompletedProcess(
        child.args, child.returncode, stdout.decode(), stderr.decode()
    )


def result_of(completed: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    document: dict[str, Any] = json.loads(completed.stdout)
    return document
