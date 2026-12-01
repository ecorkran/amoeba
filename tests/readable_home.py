"""The fixture home of slice 269's Verification Walkthrough.

Programs ``trading`` (members ``data`` and ``ui``) and ``tools`` (``lint``), a live
session behind the hub's door beside a current one, and an ``sq`` listing runs in the
three members' checkouts plus one paused run that names no directory. Each view has
something to show: a question waiting and a settled one, a request, a rejected call, a
concept, a dependency pair and two standing answers, one withdrawn.

``tests/cli/test_readable_walkthrough.py`` runs ``amoeba`` in it. By hand::

    uv run python tests/readable_home.py <new directory> [--delay SECONDS]

writes the home, the ``cf`` and ``sq`` stubs and ``<directory>/amoeba-here``, which
runs ``amoeba`` against them from whichever directory it is called in.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Final

from cf_routing import RoutedProject, write_routing_cf
from fake_sq import FakeListing, write_fake_sq
from store.question_support import claimed_question, waiting_question
from store.seed import insert_checkout, insert_member, insert_pair, insert_program
from store_open import open_local_store
from user_configs import example_config_text

from amoeba.config.home import CONFIG_FILE_NAME, SQUADRON_RUNS_PARTS, STORE_FILE_NAME
from amoeba.operations.names import OperationName
from amoeba.operations.reject_codes import RejectCode
from amoeba.store.message_rejections import record_rejection
from amoeba.store.messages import insert_request
from amoeba.store.models import QuestionKey, Session
from amoeba.store.question_closing import close_question
from amoeba.store.questions import get_question, insert_question
from amoeba.store.sessions import upsert_session
from amoeba.store.standing import give_standing, withdraw_standing
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import (
    ClosedReason,
    ConsumedMode,
    RulesFrom,
    StandingReach,
)
from amoeba.wire.times import DOOR_VERSION

TRADING: Final = "trading"
TOOLS: Final = "tools"
DATA: Final = "data"
UI: Final = "ui"
LINT: Final = "lint"
#: Each member's name, which is also its checkout directory's name.
MEMBER_NAMES: Final[Mapping[str, str]] = {
    DATA: "trading-data",
    UI: "trading-ui",
    LINT: "linter",
}
BEHIND_CLIENT_VERSION: Final = "0.2.11"
CURRENT_CLIENT_VERSION: Final = "0.2.14"
#: The paused run that names no directory, so no member can be given it.
UNPLACED_RUN: Final = "run-nowhere"
#: A day, so the sessions seeded here stay live for a walkthrough done by hand.
SESSION_STALE_SECONDS: Final = 86400
#: The runs wrapper written for a walkthrough done by hand.
WRAPPER_NAME: Final = "amoeba-here"
_WAITING: Final = QuestionKey("run-waiting", "2026-11-30T08:00:00+00:00")
_SETTLED: Final = QuestionKey("run-settled", "2026-11-29T08:00:00+00:00")


@dataclass(frozen=True)
class ReadableHome:
    """The directories of a built home. ``user_home`` is the ``HOME`` to run with."""

    root: Path

    @property
    def user_home(self) -> Path:
        return self.root / "home"

    @property
    def bin_dir(self) -> Path:
        return self.root / "bin"

    @property
    def elsewhere(self) -> Path:
        """A directory that is no Context Forge project."""
        return self.root / "elsewhere"

    def checkout(self, member: str) -> Path:
        return self.user_home / "repos" / MEMBER_NAMES[member]

    def projects(self) -> list[RoutedProject]:
        """What the routing ``cf`` knows: each member's checkout."""
        return [
            RoutedProject(member, name, self.checkout(member))
            for member, name in MEMBER_NAMES.items()
        ]

    def listing(self, *, delay_seconds: float = 0.0) -> FakeListing:
        """The ``sq`` listing: runs in the three checkouts and :data:`UNPLACED_RUN`.

        The waiting question's run is listed at its pause; unlisted, the first
        ``status`` would close the question."""
        runs = [
            _run("run-data", "running", self.checkout(DATA)),
            _run("run-ui", "running", self.checkout(UI)),
            _run(_WAITING.run_id, "paused", self.checkout(UI), _checkpoint()),
            _run("run-lint", "failed", self.checkout(LINT)),
            _run(UNPLACED_RUN, "paused", None),
        ]
        return FakeListing(
            stdout=json.dumps(runs, indent=2),
            stderr="",
            exit_code=0,
            delay_seconds=delay_seconds,
        )


def _checkpoint() -> dict[str, object]:
    """The waiting question's pause, with every field ``sq`` prints."""
    return {
        "kind": "agent_question",
        "step": "ask",
        "step_type": "dispatch",
        "is_loop": False,
        "round": None,
        "max_rounds": None,
        "verdict": None,
        "review_file": None,
        "reason": "the agent asked a question",
        "paused_at": _WAITING.paused_at,
        "resets_at": None,
        "question": "What is the file length limit?",
    }


def _run(
    run_id: str,
    status: str,
    directory: Path | None,
    checkpoint: dict[str, object] | None = None,
) -> dict[str, object]:
    return {
        "run_id": run_id,
        "pipeline": "p6",
        "status": status,
        "working_directory": None if directory is None else str(directory),
        "checkpoint": checkpoint,
    }


def build_home(root: Path, amoeba_home: Path) -> ReadableHome:
    """Make the directories under ``root`` (which must be resolved), and the config and
    store under ``amoeba_home``."""
    home = ReadableHome(root)
    for member in MEMBER_NAMES:
        home.checkout(member).mkdir(parents=True, exist_ok=True)
    home.elsewhere.mkdir(exist_ok=True)
    home.user_home.joinpath(*SQUADRON_RUNS_PARTS).mkdir(parents=True, exist_ok=True)
    amoeba_home.mkdir(parents=True, exist_ok=True)
    (amoeba_home / CONFIG_FILE_NAME).write_text(_config_text(), encoding="utf-8")
    now = datetime.now(UTC)
    with open_local_store(amoeba_home / STORE_FILE_NAME) as store:
        _seed_registry(store, home, now)
        _seed_questions(store, now)
        with store.write() as transaction:
            _seed_messages(transaction, now)
            _seed_standing(transaction, now)
            _seed_sessions(transaction, home, now)
    return home


def _config_text() -> str:
    """The contract's example config, with sessions that stay live for a day."""
    text, replaced = re.subn(
        r"(?m)^session_stale_seconds:.*$",
        f"session_stale_seconds: {SESSION_STALE_SECONDS}",
        example_config_text(),
    )
    if replaced != 1:
        raise ValueError("the example config has no session_stale_seconds line")
    return text


def _seed_registry(store: Store, home: ReadableHome, now: datetime) -> None:
    then = now - timedelta(days=3)
    with store.write() as transaction:
        for program, concept_member, concept_path in (
            (TRADING, DATA, "project-documents/user/000-concept.trading.md"),
            (TOOLS, None, None),
        ):
            insert_program(
                transaction,
                program_id=program,
                concept_member=concept_member,
                concept_path=concept_path,
                registered_at=then,
                updated_at=then,
            )
        for member, program, rules_from, rules in (
            (DATA, TRADING, RulesFrom.CONFIG_DEFAULT, ("CLAUDE.md", "AGENTS.md")),
            (UI, TRADING, RulesFrom.NAMED, ("RULES.md",)),
            (LINT, TOOLS, RulesFrom.NAMED, ()),
        ):
            insert_member(
                transaction,
                project_id=member,
                program_id=program,
                rules_paths=rules,
                authorize_allow=(),
                authorize_deny=(),
                registered_at=then,
                updated_at=then,
                rules_from=rules_from,
                name=MEMBER_NAMES[member],
            )
            insert_checkout(
                transaction,
                member_id=member,
                cf_project_id=member,
                path=str(home.checkout(member)),
                now=then,
            )
        insert_pair(
            transaction,
            program_id=TRADING,
            provider_id=DATA,
            consumer_id=UI,
            consumed=ConsumedMode.FROM_SOURCE,
            registered_at=then,
            updated_at=then,
        )


def _seed_questions(store: Store, now: datetime) -> None:
    """One question waiting on the PM (``ui``) and one dismissed (``data``)."""
    with store.write() as transaction:
        insert_question(transaction, waiting_question(_WAITING, member_id=UI), now=now)
        insert_question(
            transaction,
            claimed_question(_SETTLED, member_id=DATA),
            now=now - timedelta(hours=3),
        )
        claimed = get_question(transaction, _SETTLED)
        if claimed is None:
            raise ValueError("the question just inserted is missing")
        close_question(
            transaction,
            _SETTLED,
            ClosedReason.DISMISSED,
            "not needed",
            claimed.state,
            claimed.updated_at,
            now - timedelta(hours=1),
        )


def _seed_messages(transaction: Transaction, now: datetime) -> None:
    """An open request and a rejected call, each with text too long for its column."""
    insert_request(
        transaction,
        message_id="request-0001",
        from_member=UI,
        to_member=DATA,
        parent_id=None,
        parent_depth=None,
        subject="Add the settled price column to the daily bars export so that the "
        "chart can draw the settlement line",
        body="The chart needs it.",
        ttl=timedelta(days=30),
        now=now - timedelta(hours=5),
    )
    record_rejection(
        transaction,
        UI,
        OperationName.SEND.value,
        "nobody",
        None,
        None,
        RejectCode.MALFORMED.value,
        "no member is named nobody; the members are trading-data, trading-ui and "
        "linter, and a request goes to one of them",
        now - timedelta(hours=4),
    )


def _seed_standing(transaction: Transaction, now: datetime) -> None:
    give_standing(
        transaction,
        "Keep the public API as it is unless the request that asks for a change names "
        "every consumer of the part that changes, and says how each of them moves.",
        StandingReach.ALL,
        None,
        None,
        now - timedelta(days=2),
    )
    withdrawn, _new = give_standing(
        transaction,
        "Prefer SQLite for local state.",
        StandingReach.PROGRAM,
        TRADING,
        None,
        now - timedelta(days=2),
    )
    withdraw_standing(transaction, withdrawn, "superseded", now - timedelta(days=1))


def _seed_sessions(transaction: Transaction, home: ReadableHome, now: datetime) -> None:
    """A session behind the hub's door (``data``) and a current one (``ui``)."""
    for member, client_version, door_version, confirmed in (
        (DATA, BEHIND_CLIENT_VERSION, DOOR_VERSION - 1, False),
        (UI, CURRENT_CLIENT_VERSION, DOOR_VERSION, True),
    ):
        upsert_session(
            transaction,
            Session(
                session_id=f"session-{member}",
                member_id=member,
                client="claude-code",
                directory=str(home.checkout(member)),
                started_at=now - timedelta(hours=2),
                heartbeat_at=now,
                push_confirmed_at=now if confirmed else None,
                client_version=client_version,
                door_version=door_version,
            ),
        )


def _write_wrapper(home: ReadableHome, amoeba_home: Path) -> Path:
    """A script that runs this checkout's ``amoeba`` in ``home``."""
    environment = {
        "HOME": str(home.user_home),
        "AMOEBA_HOME": str(amoeba_home),
        "PATH": f"{home.bin_dir}:/usr/bin:/bin",
    }
    settings = " ".join(
        f"{name}={shlex.quote(value)}" for name, value in environment.items()
    )
    amoeba = shlex.quote(str(Path(sys.executable).with_name("amoeba")))
    wrapper = home.root / WRAPPER_NAME
    wrapper.write_text(
        f'#!/bin/sh\nexec env {settings} {amoeba} "$@"\n', encoding="utf-8"
    )
    wrapper.chmod(0o755)
    return wrapper


def _main() -> None:
    parser = argparse.ArgumentParser(description="Write the walkthrough's home.")
    parser.add_argument("directory", type=Path, help="a directory that does not exist")
    parser.add_argument(
        "--delay",
        type=float,
        default=0.0,
        help="seconds each cf get and sq runs list takes",
    )
    arguments = parser.parse_args()
    root: Path = arguments.directory.resolve()
    root.mkdir(parents=True)  # refuses a directory that exists: nothing is overwritten
    amoeba_home = root / "amoeba-home"
    home = build_home(root, amoeba_home)
    write_routing_cf(home.bin_dir, home.projects(), delay_seconds=arguments.delay)
    write_fake_sq(
        home.bin_dir,
        waits={},
        run_exit_code=0,
        run_stderr="",
        runs_list=home.listing(delay_seconds=arguments.delay),
    )
    wrapper = _write_wrapper(home, amoeba_home)
    print(f"amoeba:      {wrapper}")
    print(f"member repo: {home.checkout(DATA)}")
    print(f"no project:  {home.elsewhere}")
    print(f"cf get log:  {home.bin_dir / 'cf_get_directories.txt'}")


if __name__ == "__main__":
    _main()
