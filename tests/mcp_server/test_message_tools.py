"""``send``, ``inbox``, ``reply`` and ``cancel`` give the same result through both doors
(slice 240): the CLI as a real subprocess, the MCP tool through ``call_tool``, a fake
``cf`` first on ``PATH`` for both and the real operations behind them.

The rows, the ``directory`` rule and the notice are in ``test_tools.py``.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import anyio
import mcp_types as types
import pytest
from cf_fixtures import DEFAULT_WORKTREE, write_fake_cf_with_projects
from cli.cli_support import PROJECT_NAME, result_of, run_amoeba, write_config
from store.seed import insert_member
from store_open import open_local_store

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.config.home import store_path
from amoeba.mcp import server
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from mcp_server.presence_rig import idle_presence

#: Wall-clock fields; everything else in a result is deterministic.
CLOCK_FIELDS = {"created_at", "accepted_at", "state_changed_at", "expires_at"}
HASH = "ab12" * 10
SEND_CLI = (
    "send",
    "--id",
    "ask-1",
    "--to",
    PROJECT_NAME,
    "--subject",
    "a subject",
    "--body",
    "a body",
)
SEND_TOOL: dict[str, object] = {
    "id": "ask-1",
    "to": PROJECT_NAME,
    "subject": "a subject",
    "body": "a body",
}


@pytest.fixture(autouse=True)
def _fake_cf_on_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The MCP door runs ``cf`` in this process, so ``PATH`` must find the fake."""
    bin_dir = tmp_path / "bin"
    write_fake_cf_with_projects(bin_dir, DEFAULT_WORKTREE)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def _use_home(
    monkeypatch: pytest.MonkeyPatch,
    home: Path,
    tmp_path: Path,
    before: Sequence[Sequence[str]],
    seed: Callable[[], None] | None = None,
) -> None:
    """A fresh Amoeba home with this repo registered, ``seed`` run on its store (a
    second member, say) and ``before`` run on the CLI."""
    monkeypatch.setenv("AMOEBA_HOME", str(home))
    write_config()
    assert run_amoeba(tmp_path, "add").returncode == EXIT_OK
    if seed is not None:
        seed()
    for arguments in before:
        assert run_amoeba(tmp_path, *arguments).returncode == EXIT_OK


def _through_mcp(
    name: str, arguments: Mapping[str, object]
) -> tuple[dict[str, Any], bool]:
    async def run() -> types.CallToolResult:
        return await server.call_tool(name, arguments, idle_presence())

    result = anyio.run(run)
    (block,) = result.content
    assert isinstance(block, types.TextContent)
    document: dict[str, Any] = json.loads(block.text)
    return document, bool(result.is_error)


def _drop_clock(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    return {key: value for key, value in pairs if key not in CLOCK_FIELDS}


def _without_clock(document: dict[str, Any]) -> dict[str, Any]:
    stripped: dict[str, Any] = json.loads(
        json.dumps(document), object_pairs_hook=_drop_clock
    )
    return stripped


def _without_ids(document: Any) -> Any:
    """``document`` with every 32-hex member id replaced by a marker: each home makes
    its own member, so the two doors' ids differ (261 D1)."""
    return json.loads(re.sub(r"\b[0-9a-f]{32}\b", "<id>", json.dumps(document)))


def _compare(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    before: Sequence[Sequence[str]],
    cli: Sequence[str],
    tool: str,
    arguments: Mapping[str, object],
    exit_code: int,
    seed: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Run ``cli`` in one fresh home and ``tool`` in another, each after ``before``,
    and return the (equal) result document."""
    _use_home(monkeypatch, tmp_path / "home-cli", tmp_path, before, seed)
    completed = run_amoeba(tmp_path, *cli, as_json=True)
    assert completed.returncode == exit_code, completed.stderr
    _use_home(monkeypatch, tmp_path / "home-mcp", tmp_path, before, seed)

    document, is_error = _through_mcp(tool, {"directory": str(tmp_path), **arguments})

    assert not is_error
    assert _without_ids(_without_clock(document)) == _without_ids(
        _without_clock(result_of(completed))
    )
    assert document["notice"] == QUOTED_DATA_NOTICE
    return document


def test_send_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[],
        cli=SEND_CLI,
        tool="send",
        arguments=SEND_TOOL,
        exit_code=EXIT_OK,
    )

    assert document["outcome"] == "sent"
    assert document["request"]["id"] == "ask-1"


def test_a_rejected_send_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[],
        cli=(*SEND_CLI, "--parent", "nowhere"),
        tool="send",
        arguments={**SEND_TOOL, "parent": "nowhere"},
        exit_code=EXIT_REJECTED,
    )

    assert document["rejection"] == "parent_unknown"


def test_inbox_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[SEND_CLI],
        cli=("inbox", "--since", "0"),
        tool="inbox",
        arguments={"since": 0},
        exit_code=EXIT_OK,
    )

    assert [item["message_id"] for item in document["deliveries"]] == ["ask-1"]
    assert document["as_of_seq"] == 1


def test_reply_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[SEND_CLI, ("reply", "ask-1", "accept")],
        cli=("reply", "ask-1", "done", "--text", "shipped", "--commit", HASH),
        tool="reply",
        arguments={"id": "ask-1", "action": "done", "text": "shipped", "commit": HASH},
        exit_code=EXIT_OK,
    )

    assert document["request"]["state"] == "done"


def test_a_rejected_reply_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[],
        cli=("reply", "nothing", "accept"),
        tool="reply",
        arguments={"id": "nothing", "action": "accept"},
        exit_code=EXIT_REJECTED,
    )

    assert document["rejection"] == "unknown_request"


def test_cancel_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[SEND_CLI],
        cli=("cancel", "ask-1", "--reason", "not needed"),
        tool="cancel",
        arguments={"id": "ask-1", "reason": "not needed"},
        exit_code=EXIT_OK,
    )

    assert document["request"]["state"] == "cancelled"


def test_a_message_tool_without_a_directory_is_an_error_naming_the_field(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_home(monkeypatch, tmp_path / "home", tmp_path, [])

    for name in ("send", "inbox", "reply", "cancel"):

        async def run(tool: str = name) -> types.CallToolResult:
            return await server.call_tool(tool, {}, idle_presence())

        result = anyio.run(run)
        (block,) = result.content
        assert isinstance(block, types.TextContent)
        assert result.is_error, name
        assert "directory is required" in block.text


# --- notes (slice 243) -------------------------------------------------------

SEND_NOTE_CLI = ("send", "--note", *SEND_CLI[1:])
SEND_NOTE_TOOL: dict[str, object] = {**SEND_TOOL, "kind": "note"}
SECOND_MEMBER = "second-member-id"


def _add_a_second_member() -> None:
    """A second active member in the registered member's program, so a program note
    has someone to reach."""
    with open_local_store(store_path()) as store, store.write() as transaction:
        row = transaction.execute(
            "SELECT program_id, added_at FROM memberships"
        ).fetchone()
        assert row is not None
        insert_member(
            transaction,
            project_id=SECOND_MEMBER,
            program_id=row[0],
            rules_paths=(),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=datetime.fromisoformat(row[1]),
            updated_at=datetime.fromisoformat(row[1]),
        )


def _program_id() -> str:
    with open_local_store(store_path()) as store, store.read() as transaction:
        row = transaction.execute("SELECT program_id FROM memberships").fetchone()
    assert row is not None
    return str(row[0])


def test_a_direct_note_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[],
        cli=SEND_NOTE_CLI,
        tool="send",
        arguments=SEND_NOTE_TOOL,
        exit_code=EXIT_OK,
    )

    assert document["outcome"] == "sent"
    assert document["request"] is None
    assert document["note"]["id"] == "ask-1"


def test_a_program_note_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_home(monkeypatch, tmp_path / "probe", tmp_path, [])
    program = _program_id()
    without_to = [part for part in SEND_NOTE_CLI if part not in ("--to", PROJECT_NAME)]
    tool_arguments = {
        key: value for key, value in SEND_NOTE_TOOL.items() if key != "to"
    }

    document = _compare(
        tmp_path,
        monkeypatch,
        before=[],
        cli=(*without_to, "--to-program", program),
        tool="send",
        arguments={**tool_arguments, "to_program": program},
        exit_code=EXIT_OK,
        seed=_add_a_second_member,
    )

    assert document["note"]["to_program"] == program
    assert document["note"]["to_member"] is None


def test_an_inbox_with_notes_gives_equal_results_through_both_doors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = _compare(
        tmp_path,
        monkeypatch,
        before=[SEND_NOTE_CLI],
        cli=("inbox", "--since", "0"),
        tool="inbox",
        arguments={"since": 0},
        exit_code=EXIT_OK,
    )

    assert [note["id"] for note in document["notes"]] == ["ask-1"]
    assert document["requests"] == []
