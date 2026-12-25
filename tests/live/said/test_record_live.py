"""A real session's message is recorded by the hook (slice 271, 12.2).

The session's project settings hold the ``UserPromptSubmit`` entry ``amoeba init``
writes, with this build's path in the command. The transcript is read first, so a
change in how Claude Code writes the user's entry fails here by that name.
"""

from __future__ import annotations

import json
import time
from typing import Any, Final

from amoeba.cli.claude_hooks import WANTED_ENTRIES
from live.messaging.repos import Toolchain
from live.pause.harness import AMOEBA, PauseWorld, result_of, run_amoeba
from live.said.harness import Sessions

MARKER: Final = "kumquat-271"
#: The child looks at the transcript for ten seconds and records as it goes.
RECORD_WAIT_SECONDS: Final = 40.0
POLL_SECONDS: Final = 0.5


def _install_hook(world: PauseWorld) -> None:
    # The first of the event's two entries; the other is `report-turn`'s.
    entry = json.loads(json.dumps(WANTED_ENTRIES["UserPromptSubmit"][0]))
    (hook,) = entry["hooks"]
    assert "record-said" in hook["command"]
    hook["command"] = f'"{AMOEBA}" record-said'
    settings = {"hooks": {"UserPromptSubmit": [entry]}}
    path = world.repo / ".claude" / "settings.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(settings), encoding="utf-8")


def _records(world: PauseWorld, session_id: str) -> list[dict[str, Any]]:
    deadline = time.monotonic() + RECORD_WAIT_SECONDS
    while True:
        completed = run_amoeba(world, "said", "--session", session_id)
        assert completed.returncode == 0, completed.stdout + completed.stderr
        records: Any = result_of(completed)["records"]
        if records or time.monotonic() > deadline:
            return records
        time.sleep(POLL_SECONDS)


def test_a_typed_message_is_recorded(toolchain: Toolchain, sessions: Sessions) -> None:
    world = toolchain.squadron
    _install_hook(world)
    prompt = f"Reply with the single word OK. The word of the day is {MARKER}."

    turn = sessions.run(world, prompt)

    lines = turn.transcript.read_text(encoding="utf-8").split("\n")
    entries: list[dict[str, Any]] = [json.loads(line) for line in lines if line]
    typed = [
        entry
        for entry in entries
        if entry.get("type") == "user" and MARKER in json.dumps(entry.get("message"))
    ]
    origins = [entry.get("origin") for entry in typed]
    assert origins == [{"kind": "human"}], (
        f"Claude Code no longer writes the user's entry as expected: {typed}"
    )
    records = _records(world, turn.session_id)
    assert [record["text"] for record in records] == [prompt]
    assert records[0]["entry_uuid"] == typed[0]["uuid"]
