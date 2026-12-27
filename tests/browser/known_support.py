"""A registry on two machines for the browser tests of what Amoeba knows (slice 385).

``shared`` is in both programs and checked out on both machines: it takes ``engine``'s
source in ``one`` and ``tools``' releases in ``two``. ``engine`` names a rules file it
does not have, and nothing has ``tools`` checked out. Everything is registered with the
real command, from repos with real commits.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from git_repo import commit_file, head_of
from hub_clients import HTTPS_ORIGIN, SSH_ORIGIN
from hub_fixture import FIRST, SECOND, ClientHome, FixtureHub
from report_hold import let_reports_be_due_in

from amoeba.wire.times import DOOR_VERSION
from browser.needs_you_support import call_from, stored, wait_for

ONE: Final = "one"
TWO: Final = "two"
SHARED: Final = "shared"
ENGINE: Final = "engine"
TOOLS: Final = "tools"
MISSING_RULES: Final = "RULES.md"
UNREADABLE: Final = f"rules entry '{MISSING_RULES}' matches no file"
#: ``CLAUDE.md`` on the first machine imports the second file; the other has one file.
RULES_FILE: Final = "CLAUDE.md"
IMPORTED_FILE: Final = "rules/style.md"
STANDING: Final = "Prefer the smaller change."


@dataclass(frozen=True)
class SharedCheckouts:
    """``shared``'s repo on each machine, and the commit its rules are read at."""

    paths: dict[str, Path]
    commits: dict[str, str]


def _amoeba(client: ClientHome, repo: Path, *args: str) -> None:
    done = client.run_in(repo, *args)
    assert done.code == 0, (args, done.err)


def register_two_programs(hub: FixtureHub) -> SharedCheckouts:
    """Both programs and their members, with nothing reported yet."""
    alpha, beta = hub.clients[FIRST], hub.clients[SECOND]
    shared = alpha.clone(SHARED, SSH_ORIGIN, "cf-shared-alpha")
    commit_file(shared, IMPORTED_FILE, "Short names.\n", "add the style")
    commit_file(shared, RULES_FILE, f"Be brief.\n\n@{IMPORTED_FILE}\n", "add rules")
    engine = alpha.clone(ENGINE, None, "cf-engine")
    tools = alpha.clone(TOOLS, None, "cf-tools")
    _amoeba(alpha, engine, "add", "--program", ONE, "--rules", MISSING_RULES)
    _amoeba(alpha, shared, "add", "--program", ONE, "--depends-on", ENGINE)
    _amoeba(alpha, tools, "add", "--program", TWO)
    released = f"{TOOLS}:from_release"
    _amoeba(alpha, shared, "add", "--program", TWO, "--depends-on", released)
    _amoeba(alpha, tools, "rm", "--checkout", str(tools))

    other = beta.clone(SHARED, HTTPS_ORIGIN, "cf-shared-beta")
    commit_file(other, RULES_FILE, "Be brief.\n", "add rules")
    _amoeba(beta, other, "add", "--program", ONE)
    return SharedCheckouts(
        paths={FIRST: shared, SECOND: other},
        commits={FIRST: head_of(shared), SECOND: head_of(other)},
    )


def report_rules(hub: FixtureHub) -> None:
    """One command on each machine claims its work, which holds its report, and starts
    ``amoeba report-machine``; the rules of both are stored when this returns."""
    let_reports_be_due_in(hub.layout.store_path)
    for machine in (FIRST, SECOND):
        call_from(hub, machine)
    for machine in (FIRST, SECOND):
        wait_for(lambda name=machine: _has_rules(hub, name), f"{machine}'s rules")


def _has_rules(hub: FixtureHub, machine: str) -> bool:
    query = (
        "SELECT 1 FROM machine_rules JOIN machines "
        "ON machines.machine_id = machine_rules.machine_id WHERE machines.name = ?"
    )
    return bool(stored(hub, query, machine))


def leave_behind(hub: FixtureHub, machine: str) -> None:
    """``machine`` last called with the door version before the hub's."""
    with (
        closing(sqlite3.connect(hub.layout.store_path, timeout=10)) as raw,
        raw,
    ):
        raw.execute(
            "UPDATE machines SET door_version = ? WHERE name = ?",
            (DOOR_VERSION - 1, machine),
        )
