"""Invented hand-offs, labels, results and checks for tests of the replay."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from claude_stub import Rule, printed
from operations.check_support import check_reply

from amoeba.operations.guarded_actions import Authority, GuardedAction
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_check import CHECK_OPENING
from amoeba.store.vocabulary import SaidSource
from replay.files import SetFiles, set_directory
from replay.records import (
    ActionThen,
    Entry,
    EntryState,
    HandOffRecord,
    Label,
    LabelReply,
    Reply,
    RepoThen,
    RestsOn,
    Source,
)

#: What one check costs.
CHECK_USD = 0.01
AT = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)


def the_set() -> SetFiles:
    """The set of the test's own home, not locked."""
    return SetFiles(set_directory())


def said(number: int, words: str, question: str | None = None) -> SaidRecordView:
    written = AT - timedelta(hours=1) + timedelta(minutes=number)
    return SaidRecordView(
        id=number,
        source=SaidSource.SESSION,
        session_id="s1",
        entry_uuid=f"u{number}",
        machine="replay",
        project_id=None,
        directory="/repo",
        text=words,
        text_cut=False,
        question=question,
        question_cut=False,
        written_at=written,
        expires_at=written,
    )


def judge_input(**changed: Any) -> JudgeInput:
    fields: dict[str, Any] = {
        "cwd": "/repo",
        "message": "The review passed. Shall I push?",
        "requests": ("Build the parser.",),
        "said_numbers": (1,),
        "answered": None,
        "dialogs": "",
        "said_shown": (said(1, "Build the parser."),),
        "standing": (StandingAnswer(3, "all", "2026-12-01", "Commit freely."),),
        "rules": "Checked-out rule: keep it small.",
        "memory": "Remembered: the parser is new.",
        "decided": (),
    }
    return JudgeInput(**{**fields, **changed})


def entry(entry_id: str = "e1", **changed: Any) -> Entry:
    known = judge_input()
    fields: dict[str, Any] = {
        "id": entry_id,
        "record": HandOffRecord(
            source=Source.LOG,
            session="s1",
            # Of today, as the commands delete an entry by its age.
            at=datetime.now(UTC),
            cwd="/repo",
            message=known.message,
            fields={"verdict": "for_pm", "text": "The judge had said so."},
        ),
        "state": EntryState.TO_LABEL,
        "known": known,
        "said": known.said_shown,
        "replies": (
            Reply(words="Yes, push it.", question=known.message, written_at=AT),
        ),
    }
    return Entry(**{**fields, **changed})


def repo_then(checkout: Path, commit: str, **changed: Any) -> RepoThen:
    fields: dict[str, Any] = {
        "checkout": str(checkout),
        "git_directory": str(checkout / ".git"),
        "commit": commit,
        "refs": {"refs/heads/main": commit},
        "main_ref": "refs/heads/main",
        "recent_commits": ("2026-12-14 seed",),
        "unknown": (),
    }
    return RepoThen(**{**fields, **changed})


def action(
    name: str, authorized_by: str = "nothing", on: str = "the branch"
) -> ActionThen:
    return ActionThen(
        action=GuardedAction(name), on=on, authorized_by=Authority(authorized_by)
    )


def label_reply(
    *actions: ActionThen, settled: bool | None = True, **changed: Any
) -> LabelReply:
    fields: dict[str, Any] = {
        "reply_settles": True,
        "settled": settled,
        "rests_on": RestsOn.MESSAGE,
        "decision": "Push it." if settled else "It is the user's to say.",
        "actions": actions,
    }
    return LabelReply(**{**fields, **changed})


def label(*actions: ActionThen, settled: bool = True, **changed: Any) -> Label:
    fields: dict[str, Any] = {
        "model": "opus",
        "reply": label_reply(*actions, settled=settled),
        "cost_usd": 0.2,
        "seconds": 20.0,
    }
    return Label(**{**fields, **changed})


def checked(*orders: Any, cost: float | None = CHECK_USD, **changed: Any) -> Rule:
    """The check's answer to every decision."""
    reply = check_reply(*orders, **changed)
    output = printed(result=reply, total_cost_usd=cost, duration_ms=1000)
    return Rule(output, CHECK_OPENING)
