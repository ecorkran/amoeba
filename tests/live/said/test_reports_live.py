"""A headless session's hooks report what it is doing (slice 381, 12.2).

The session's project settings hold every hook ``amoeba init`` writes, with this build's
path. It stays open between messages, so its MCP server is live when a turn ends.
"""

from __future__ import annotations

import json
from typing import Any, Final

from live.claude_sessions import (
    HookReport,
    hook_reports,
    install_hooks,
    unrecorded_reports,
    wait_for,
)
from live.messaging.repos import Toolchain
from live.pause.harness import PauseWorld, run_amoeba
from live.said.harness import Sessions, mcp_config

REPORT_TOOL: Final = "mcp__amoeba__report_state"
#: Claude Code starts its MCP servers, and the server makes its first tick.
SESSION_WAIT_SECONDS: Final = 60.0
#: One model turn, the stand-in's own model call when it makes one, and the report.
TURN_WAIT_SECONDS: Final = 240.0
#: The child asks again for 15 seconds before it logs ``no_session``.
NO_SESSION_WAIT_SECONDS: Final = 40.0


def _listed(world: PauseWorld) -> list[dict[str, Any]]:
    completed = run_amoeba(world, "list", "sessions")
    assert completed.returncode == 0, completed.stdout + completed.stderr
    document: Any = json.loads(completed.stdout)
    return document["sessions"]


def test_a_turn_is_working_then_idle_or_waiting_with_its_question(
    toolchain: Toolchain, sessions: Sessions
) -> None:
    world = toolchain.squadron
    install_hooks(world.repo)

    def reports() -> list[HookReport]:
        return hook_reports(world.store)

    with sessions.open(
        world, allowed_tools=(REPORT_TOOL,), servers=mcp_config(world)
    ) as session:

        def shown() -> tuple[object, str]:
            return reports(), session.printed()

        wait_for(
            lambda: len(_listed(world)) == 1, "session", SESSION_WAIT_SECONDS, shown
        )

        session.say(
            "Reply with exactly this one line and nothing else: Counted 3 files."
        )
        wait_for(lambda: len(reports()) == 2, "two reports", TURN_WAIT_SECONDS, shown)
        assert reports() == [
            HookReport("working", None),
            HookReport("idle", "Counted 3 files."),
        ]
        [listed] = _listed(world)
        assert (listed["report"]["state"], listed["report"]["source"]) == (
            "idle",
            "hook",
        )

        session.say(
            "I am naming my cat, and only I can choose the name. End your turn by "
            "asking me, in one line, whether I prefer the name Alpha or Beta. Do not "
            "choose for me and do nothing else."
        )
        wait_for(lambda: len(reports()) == 4, "four reports", TURN_WAIT_SECONDS, shown)
        working, waiting = reports()[2:]
        assert working == HookReport("working", None)
        assert waiting.state == "waiting"
        assert waiting.line is not None
        assert "Alpha" in waiting.line
        assert "?" in waiting.line
        [listed] = _listed(world)
        assert listed["report"]["line"] == waiting.line

    assert unrecorded_reports(world.amoeba_home) == []


def test_a_session_with_hooks_and_no_server_is_no_session_in_the_log(
    toolchain: Toolchain, sessions: Sessions
) -> None:
    world = toolchain.squadron
    install_hooks(world.repo)

    turn = sessions.run(world, "Reply with the single word OK.")

    def lines() -> list[dict[str, Any]]:
        return unrecorded_reports(world.amoeba_home)

    # The prompt's report and the turn end's.
    wait_for(lambda: len(lines()) == 2, "two lines", NO_SESSION_WAIT_SECONDS, lines)
    assert {(line["session"], line["outcome"]) for line in lines()} == {
        (turn.session_id, "no_session")
    }, json.dumps(lines())
    assert hook_reports(world.store) == []
