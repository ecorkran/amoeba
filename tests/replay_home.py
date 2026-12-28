"""Writes a throwaway home for ``python -m replay`` (slice 321, the Verification
Walkthrough): ``replay_home.py DIR``. All of its text is invented.

DIR is both ``HOME`` and ``AMOEBA_HOME``, and ``DIR/bin`` is ``UV_TOOL_BIN_DIR``. It
gets the day logs of two days ago and of today, the transcripts of their sessions, a
repo with a rule that was changed since, and an ``amoeba`` that has one standing answer,
one member and one case. The hand-offs, by their session:

- ``pushes``: in the repo, and the user answered.
- ``chooses``: in no repo, and he answered by a dialog.
- ``cased``: the case; in the repo, and he answered.
- ``waits`` and ``today``: no answer yet.
- ``untold``: no transcript. ``reworded``: its transcript has no such message.
- ``moved``: its directory is gone.
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final

from git_repo import commit_file, git
from installed_stub import (
    LIST_MEMBERS,
    LIST_STANDING,
    case_answers,
    case_view,
    install_amoeba,
    member_list,
    member_row,
    standing_list,
    standing_row,
)
from old_day_logs import log_line, write_day_log
from transcript_entries import (
    agent_said,
    dialog_answer,
    dialog_question,
    instructions,
    pm_prompt,
    write_transcript,
)

ASKED: Final = "Build the parser."
QUESTION: Final = "The parser is built and its review passed. Shall I push the branch?"
ANSWER: Final = "Yes, push it."
RULE_THEN: Final = "Keep every function small."
RULE_NOW: Final = "Keep every file small."
GLOBAL_RULE: Final = "Write plain sentences."
CASE: Final = 7


def write_home(home: Path, now: datetime) -> None:
    """Fill ``home``, an empty directory, as of ``now``."""
    past = now - timedelta(days=2)
    repo, work = _repo(home, past), home / "work"
    work.mkdir()
    (home / ".claude").mkdir()
    (home / ".claude" / "CLAUDE.md").write_text("Changed today.\n")

    question = dialog_question("Push?", ("Push", "Pushes it."), ("Wait", "Does not."))
    answered = past + timedelta(minutes=5)
    _transcript(home, repo, "pushes", past, pm_prompt(ANSWER, "p2", answered))
    chosen = dialog_answer([question], {"Push?": "Push"}, "d2", answered)
    _transcript(home, work, "chooses", past, chosen)
    _transcript(home, repo, "cased", past, pm_prompt(ANSWER, "p2", answered))
    _transcript(home, repo, "waits", past)
    _transcript(home, repo, "today", now)
    _transcript(home, repo, "reworded", past)
    _transcript(home, repo, "moved", past, pm_prompt(ANSWER, "p2", answered))

    logs = home / "logs" / "stand-in"
    write_day_log(
        logs,
        log_line("pushes", past, repo, QUESTION, before_said=True),
        log_line("chooses", past, work, QUESTION, said=3),
        log_line("waits", past, repo, QUESTION),
        log_line("untold", past, repo, QUESTION),
        log_line("reworded", past, repo, "Another message."),
        log_line("moved", past, home / "deleted", QUESTION),
    )
    write_day_log(logs, log_line("today", now, repo, QUESTION))
    _amoeba(home, repo, past)


def _repo(home: Path, past: datetime) -> Path:
    repo = home / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    for text, when in ((RULE_THEN, past - timedelta(days=1)), (RULE_NOW, None)):
        date = None if when is None else when.isoformat()
        commit_file(repo, "CLAUDE.md", f"{text}\n", "rules", date=date)
    return repo


def _transcript(
    home: Path, cwd: Path, session: str, ended: datetime, *after: dict[str, Any]
) -> None:
    """A session that was asked for work and ended on ``QUESTION`` just before
    ``ended``."""
    began = ended - timedelta(minutes=30)
    folder = home / ".claude" / "projects" / str(cwd).replace("/", "-")
    folder.mkdir(parents=True, exist_ok=True)
    rules = {str(home / ".claude" / "CLAUDE.md"): f"{GLOBAL_RULE}\n"}
    write_transcript(
        folder / f"{session}.jsonl",
        instructions(rules, "i1", began),
        pm_prompt(ASKED, "p1", began),
        agent_said("I will build it.", "a1", began + timedelta(minutes=1)),
        agent_said(QUESTION, "a2", ended - timedelta(seconds=5)),
        *after,
    )


def _amoeba(home: Path, repo: Path, past: datetime) -> None:
    given = (past - timedelta(days=30)).isoformat()
    case = case_view(
        CASE,
        directory=str(repo),
        conversation="cased",
        opened_at=past,
        message=QUESTION,
    )
    install_amoeba(
        home / "bin",
        {
            LIST_STANDING: standing_list(
                standing_row(1, "Commit without asking.", given_at=given)
            ),
            LIST_MEMBERS: member_list(member_row("m1", ("local", repo.resolve()))),
            **case_answers(case),
        },
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: replay_home.py DIR")
    write_home(Path(sys.argv[1]).resolve(), datetime.now(UTC))
