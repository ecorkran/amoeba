"""An interactive session's hooks report its dialogs and permission prompts, and a
session started from its shell does not report for it (slice 381, 12.3)."""

from __future__ import annotations

import shlex
import time
import uuid
from pathlib import Path
from typing import Any, Final

from live.channels.harness import (
    KEY_ENTER,
    PROMPTED_CALL_WAIT_SECONDS,
    STARTUP_SCREEN_WAIT_SECONDS,
    ClaudeSession,
)
from live.channels.signed_in_page import confirm_push
from live.channels.world import FORGE, ChannelWorld, session_in, sessions_of, wait_until
from live.claude_sessions import (
    HookReport,
    hook_reports,
    install_hooks,
    remove_session_files,
    report_children,
    unrecorded_reports,
    wait_for,
)

REPORT_TOOL: Final = "mcp__amoeba__report_state"
QUESTION: Final = "Do you prefer Alpha or Beta?"
#: Claude Code sends the notification of an open dialog or prompt after about six.
NOTIFICATION_WAIT_SECONDS: Final = 30.0
#: Longer than a report child takes to reach the store.
CHILD_SETTLE_SECONDS: Final = 5.0
NO_SESSION_WAIT_SECONDS: Final = 40.0
#: Two model turns, one of them the session's that is started from the shell.
NESTED_WAIT_SECONDS: Final = 240.0
KEY_ESCAPE: Final = "\x1b"


def _started(
    world: ChannelWorld, name: str, tools: tuple[str, ...], *claude_args: str
) -> ClaudeSession:
    """A ready session in ``cf-s`` with the hooks, listed as live."""
    install_hooks(world.forge.repo)
    session, _, _ = session_in(
        world,
        world.forge.repo,
        name,
        more_tools=(REPORT_TOOL, *tools),
        claude_args=claude_args,
    )
    session.start()
    try:
        wait_until(
            session,
            lambda: bool(sessions_of(world, FORGE)),
            "a live session",
            STARTUP_SCREEN_WAIT_SECONDS,
        )
    except BaseException:
        session.terminate()
        raise
    return session


def _shown(world: ChannelWorld) -> HookReport | None:
    """What ``status`` shows the one session is doing."""
    [session] = sessions_of(world, FORGE)
    report: dict[str, Any] | None = session["report"]
    return None if report is None else HookReport(report["state"], report["line"])


def _wait_for_report(
    session: ClaudeSession, world: ChannelWorld, report: HookReport, seconds: float
) -> None:
    wait_until(
        session,
        lambda: report in hook_reports(world.forge.store),
        f"{report} (made: {hook_reports(world.forge.store)})",
        seconds,
    )


def test_a_dialog_is_waiting_with_its_question_until_it_is_answered(
    channel_world: ChannelWorld,
) -> None:
    home = channel_world.forge.amoeba_home
    session = _started(channel_world, "dialog", ("Bash(sleep:*)",))
    try:
        session.type_prompt(
            "Use the AskUserQuestion tool once, now, with the one question "
            f"'{QUESTION}' and the options Alpha and Beta. When I have answered, reply "
            "with the single word Done."
        )
        asked = HookReport("waiting", QUESTION)
        _wait_for_report(session, channel_world, asked, PROMPTED_CALL_WAIT_SECONDS)
        assert _shown(channel_world) == asked

        # The notification of the open dialog starts a report of its own, with no line.
        started = report_children(home)
        wait_until(
            session,
            lambda: report_children(home) > started,
            "the open dialog's notification",
            NOTIFICATION_WAIT_SECONDS,
        )
        time.sleep(CHILD_SETTLE_SECONDS)
        assert _shown(channel_world) == asked

        session.send(KEY_ENTER)
        answered = HookReport("working", f"Answered: {QUESTION}")
        _wait_for_report(session, channel_world, answered, PROMPTED_CALL_WAIT_SECONDS)
        assert HookReport("waiting", None) not in hook_reports(
            channel_world.forge.store
        )
    finally:
        session.terminate()


def test_a_permission_prompt_left_open_is_waiting_with_no_line(
    channel_world: ChannelWorld,
) -> None:
    # Auto mode, the default, asks for few permissions; this mode asks.
    session = _started(channel_world, "permission", (), "--permission-mode", "default")
    try:
        session.type_prompt(
            "Run this exact command with the Bash tool: touch asked.txt"
        )
        waiting = HookReport("waiting", None)
        _wait_for_report(session, channel_world, waiting, PROMPTED_CALL_WAIT_SECONDS)
        assert _shown(channel_world) == waiting
        assert not (channel_world.forge.repo / "asked.txt").exists()
        session.send(KEY_ESCAPE)
    finally:
        session.terminate()


def test_a_turn_that_a_channel_event_starts_is_working(
    channel_world: ChannelWorld,
) -> None:
    """``needs_you`` leaves out a session whose case was answered until it reports that
    it works (slice 324, D2), and the answer reaches it as a channel event."""
    session = _started(channel_world, "woken", ())
    try:
        # Nobody types a prompt: the note's event starts the only turn.
        confirm_push(channel_world, session)
        wait_until(
            session,
            lambda: bool(hook_reports(channel_world.forge.store)),
            "a hook's report",
            PROMPTED_CALL_WAIT_SECONDS,
        )
        assert hook_reports(channel_world.forge.store)[0] == HookReport("working", None)
    finally:
        session.terminate()


def _nested_command(world: ChannelWorld, session_id: str) -> Path:
    """A script that runs ``claude -p`` in the same checkout, so with the same hooks,
    and with no ``amoeba-mcp``."""
    output = world.scratch / "nested.out"
    command = [
        "claude",
        "-p",
        "--model",
        world.model,
        "--session-id",
        session_id,
        "--setting-sources",
        "project,local",
        "--strict-mcp-config",
        "Reply with the single word OK.",
    ]
    script = world.scratch / "nested.sh"
    script.write_text(
        f"#!/bin/sh\n{shlex.join(command)} > {shlex.quote(str(output))} 2>&1\n",
        encoding="utf-8",
    )
    return script


def test_a_session_started_from_the_shell_does_not_report_for_the_outer_one(
    channel_world: ChannelWorld,
) -> None:
    home = channel_world.forge.amoeba_home
    nested_id = str(uuid.uuid4())
    script = _nested_command(channel_world, nested_id)
    session = _started(channel_world, "outer", (f"Bash(sh {script})",))

    def lines() -> list[dict[str, Any]]:
        return [
            line for line in unrecorded_reports(home) if line["session"] == nested_id
        ]

    def shown() -> tuple[object, ...]:
        return lines(), hook_reports(channel_world.forge.store), session.last_screen()

    try:
        session.type_prompt(
            f"Run this exact command with the Bash tool: sh {script} . Then reply with "
            "exactly this one line and nothing else: The outer turn ended."
        )
        ended = HookReport("idle", "The outer turn ended.")
        _wait_for_report(session, channel_world, ended, NESTED_WAIT_SECONDS)
        # The inner session's prompt and turn end found no session of their own.
        wait_for(lambda: len(lines()) == 2, "two lines", NO_SESSION_WAIT_SECONDS, shown)
        assert {line["outcome"] for line in lines()} == {"no_session"}
        assert (channel_world.scratch / "nested.out").read_text().strip() == "OK"
        assert hook_reports(channel_world.forge.store) == [
            HookReport("working", None),
            ended,
        ]
        assert _shown(channel_world) == ended
    finally:
        session.terminate()
        remove_session_files(nested_id)
