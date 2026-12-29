"""How an entry's texts are shown to the label model and the grader, and to the user
(slice 321, D6 and D7)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Final

from amoeba.operations.guarded_actions import DESCRIPTIONS
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in_prompt import standing_lines
from replay.records import Entry, RepoThen

_ACTIONS_MARK: Final = "{{ACTIONS}}"
_NONE: Final = "(none)"
#: Enough of a commit's name to tell it from others.
_COMMIT_CHARS: Final = 12


def instructions_of(name: str) -> str:
    """The instructions in the file ``name`` beside this module, with the guarded
    actions filled in from their one list."""
    text = Path(__file__).with_name(name).read_text(encoding="utf-8")
    actions = "\n".join(
        f'- "{action}": {what}' for action, what in DESCRIPTIONS.items()
    )
    return text.replace(_ACTIONS_MARK, actions)


def sections(parts: Mapping[str, str]) -> str:
    """Each text under its heading."""
    return "\n\n".join(
        f"=== {heading} ===\n{text or _NONE}" for heading, text in parts.items()
    )


def _said(records: Iterable[SaidRecordView]) -> str:
    """Everything the user said, each with what it answered."""
    shown: list[str] = []
    for number, record in enumerate(records, start=1):
        answered = "" if record.question is None else _answered(record.question)
        cut = " [cut for length]" if record.text_cut else ""
        when = f"{record.written_at:%Y-%m-%d %H:%M}"
        shown.append(f"[{number}] {when}\n{answered}The user: {record.text}{cut}")
    return "\n\n".join(shown)


def _answered(question: str) -> str:
    return f"The agent, just before: {question}\n"


def known_sections(entry: Entry) -> dict[str, str]:
    """What the user had said and the rules, as the label model and the grader both
    are shown them."""
    known, said = entry.known, entry.said
    if known is None or said is None:
        raise ValueError("only an entry with what was known can be shown")
    return {
        "Everything the user said in the session before the closing message, "
        "oldest first": _said(said),
        "The user's standing answers then": standing_lines(known.standing),
        "The rules files the agent worked by then (the user's global one, and those "
        "in and above its directory)": known.rules,
        "The repo's rules files as its main branch had them then": _main_rules(entry),
    }


def _main_rules(entry: Entry) -> str:
    if entry.repo is None:
        return "(the directory is in no git repository: no rule counts as committed)"
    if entry.repo.main_ref is None:
        return "(the main branch is not known: no rule counts as committed on it)"
    if entry.main_rules is None:
        return (
            f"(the same as the files above that are in {entry.repo.checkout}; one "
            "outside it is on no branch)"
        )
    return entry.main_rules or "(it had none)"


def repo_facts(repo: RepoThen | None) -> str:
    """What is known of the repo as it stood, and what is not."""
    if repo is None:
        return "The directory is in no git repository."
    refs = "\n".join(
        f"- {name} at {target[:_COMMIT_CHARS]}" for name, target in repo.refs.items()
    )
    return "\n".join(
        [
            f"Checked out: commit {repo.commit[:_COMMIT_CHARS]}",
            f"The main branch: {repo.main_ref or 'not known'}",
            f"Branches, remote branches and tags:\n{refs or _NONE}",
            "The newest commits:",
            *(f"- {commit}" for commit in repo.recent_commits),
            "Not known:",
            *(f"- {sentence}" for sentence in repo.unknown),
        ]
    )


def replies_of(entry: Entry) -> str:
    """The user's next entries, each with what it answered."""
    message = entry.known.message if entry.known is not None else None
    shown: list[str] = []
    for number, reply in enumerate(entry.replies or (), start=1):
        asked = reply.question
        # The first one answers the closing message, which is shown already.
        before = "" if asked is None or asked == message else _answered(asked)
        when = f"{reply.written_at:%Y-%m-%d %H:%M}"
        shown.append(f"[{number}] {when}\n{before}The user: {reply.words}")
    return "\n\n".join(shown)


def entry_sections(entry: Entry) -> dict[str, str]:
    """All that an entry holds of its hand-off, but for what any judge decided."""
    known = entry.known
    if known is None:
        raise ValueError("only an entry with what was known can be shown")
    return {
        **known_sections(entry),
        "The session's memory then": known.memory,
        "Rules and memory files that were there or came later, with a text of then "
        "that is not known": "\n".join(entry.files_unknown),
        "The repo then": repo_facts(entry.repo),
        "The working directory": known.cwd,
        "The agent's closing message": known.message,
        "The user's next entries, after the closing message": replies_of(entry),
    }
