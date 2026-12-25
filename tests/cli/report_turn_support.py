"""What the ``report-turn`` tests share (slice 381): captured hook input, a spawner
that keeps the report its child would be given, the log, and a hub with a session."""

from __future__ import annotations

import io
import json
import os
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from hub.call_support import ALPHA_TOKEN
from hub.in_process_hub import InProcessHub
from hub.session_door_support import join, serving_hub
from mcp_server.presence_rig import MEMBER_ID
from ps_fakes import CLIENT_PID, fake_ps

from amoeba.cli.day_log import recent_lines
from amoeba.cli.report_turn_command import (
    REPORT_ENV_VAR,
    REPORT_LOG_NAME,
    run_report_turn,
)
from amoeba.config.home import logs_dir
from amoeba.operations.client_process import PsRunner
from amoeba.store.models import Session, SessionReport
from amoeba.store.session_reports import newest_reports
from amoeba.store.sessions import upsert_session
from amoeba.upstream.squadron.launch import LaunchLogs
from amoeba.wire.times import DOOR_VERSION

FIXTURES = Path(__file__).parents[1] / "fixtures" / "hooks"
#: Claude Code's id of the captured session.
CAPTURED_SESSION = "afbf79d5-ff02-41e0-b2cf-785195a13f2e"
#: The id of the session the hub lists.
SESSION_ID = "c" * 32
MARKER = "XQZREPORTXQZ"


@dataclass
class SpawnedReports:
    """A spawner that starts nothing and keeps what each child would be given."""

    result: Any = None
    calls: list[tuple[list[str], Path, LaunchLogs]] = field(
        default_factory=lambda: list[tuple[list[str], Path, LaunchLogs]]()
    )
    reports: list[dict[str, Any]] = field(
        default_factory=lambda: list[dict[str, Any]]()
    )

    def __call__(self, argv: Sequence[str], cwd: Path, logs: LaunchLogs) -> Any:
        self.calls.append((list(argv), cwd, logs))
        self.reports.append(json.loads(os.environ[REPORT_ENV_VAR]))
        if isinstance(self.result, Exception):
            raise self.result
        return self.result

    def said(self) -> list[tuple[str, str | None]]:
        """Each report's state and line."""
        return [(report["state"], report["line"]) for report in self.reports]


def captured(name: str, cwd: Path, **changed: object) -> dict[str, Any]:
    """The captured input of ``tests/fixtures/hooks/<name>.json``, run in ``cwd``."""
    document = json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
    return {**document, "cwd": str(cwd), **changed}


def run_hook(
    monkeypatch: pytest.MonkeyPatch,
    hook_input: dict[str, Any] | str,
    spawner: SpawnedReports | None = None,
    ps_runner: PsRunner | None = None,
) -> tuple[int, SpawnedReports]:
    """The hook, given ``hook_input`` on stdin; its exit code and what it started."""
    spawned = spawner or SpawnedReports()
    text = hook_input if isinstance(hook_input, str) else json.dumps(hook_input)
    monkeypatch.setattr("sys.stdin", io.StringIO(text))
    code = run_report_turn(
        send=False, spawner=spawned, ps_runner=ps_runner or fake_ps()
    )
    return code, spawned


def report_log() -> list[dict[str, Any]]:
    """The ``report`` log's lines of the last hour, without their time."""
    since = datetime.now(UTC) - timedelta(hours=1)
    return [
        {key: value for key, value in line.items() if key != "at"}
        for line in recent_lines(REPORT_LOG_NAME, since)
    ]


def files_holding(text: str) -> list[Path]:
    """Every file under the logs that holds ``text``."""
    return [
        path
        for path in logs_dir().rglob("*")
        if path.is_file() and text in path.read_text(encoding="utf-8", errors="replace")
    ]


def give_report(monkeypatch: pytest.MonkeyPatch, **changed: object) -> None:
    """Leave a report in the environment, as the hook does for its child."""
    report = {
        "state": "working",
        "line": MARKER,
        "client_process": CLIENT_PID,
        "hook_order": 100,
        "session": CAPTURED_SESSION,
        **changed,
    }
    monkeypatch.setenv(REPORT_ENV_VAR, json.dumps(report))


# --- the hub ------------------------------------------------------------------------


@contextmanager
def joined_hub(tmp_path: Path) -> Generator[InProcessHub]:
    """A serving hub this machine is joined to, with its member and no session."""
    with serving_hub(tmp_path) as hub:
        join(hub)
        yield hub


def list_session(hub: InProcessHub) -> None:
    """The member's session on this machine, as its first tick stores it."""
    alpha = hub.rig.machine(ALPHA_TOKEN)
    assert alpha is not None
    now = hub.rig.clock()
    with hub.rig.open_store() as store:
        store.act_as(alpha)
        with store.write() as transaction:
            upsert_session(
                transaction,
                Session(
                    session_id=SESSION_ID,
                    member_id=MEMBER_ID,
                    client="claude-code",
                    directory="/work/the-member",
                    started_at=now,
                    heartbeat_at=now,
                    push_confirmed_at=None,
                    client_version="0.2.3",
                    door_version=DOOR_VERSION,
                    client_process=CLIENT_PID,
                ),
            )


def shown_on(hub: InProcessHub) -> tuple[str, str | None] | None:
    """The state and line of the session's newest report on the hub."""
    found = _newest_on(hub)
    return None if found is None else (found.state.value, found.line)


def conversation_on(hub: InProcessHub) -> str | None:
    """The conversation of the session's newest report on the hub."""
    found = _newest_on(hub)
    assert found is not None
    return found.conversation_id


def _newest_on(hub: InProcessHub) -> SessionReport | None:
    with hub.rig.open_store() as store, store.read() as transaction:
        return newest_reports(transaction, (SESSION_ID,)).get(SESSION_ID)
