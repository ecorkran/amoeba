"""What the check may see of a past hand-off, and which of a decision's grants hold for
it (slice 323, D9).

No record was used before and the user has written nothing since: an entry has neither.
"""

from __future__ import annotations

import subprocess
import time
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path, PurePosixPath
from typing import Final

from amoeba.cli.stand_in_rules import MAIN_RULES_SECONDS, rules_at
from amoeba.operations.check_input import (
    CheckInput,
    MainRules,
    TypedWords,
    bounded_input,
)
from amoeba.operations.grants import Facts, confirm
from amoeba.operations.rules_gather import LimitedRun
from amoeba.operations.said_models import SAID_LIST_LIMIT, SaidRecordView
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.steps.models_cases import CaseCheck
from replay.records import Entry

_BRANCHES: Final = ("refs/heads/", "refs/remotes/")


def check_then(entry: Entry, mandate: ShownMandate | None = None) -> CheckInput:
    """What the hook would have shown the check at ``entry``'s hand-off, but for the
    rest of a message longer than a record: an entry has no more of it, so it counts as
    words left out. ``mandate`` is the invented one of a run that has it."""
    return replace(shown_then(entry, _rules_then(entry)), mandate=mandate)


def shown_then(entry: Entry, rules: MainRules) -> CheckInput:
    """The user's words before the hand-off, with ``rules``. The newest records are
    those the hub would have given; it gives no more, so older words have no number."""
    said = entry.said or ()
    newest = said[-SAID_LIST_LIMIT:]
    older = said[: len(said) - len(newest)]
    return bounded_input(
        (
            *(replace(_typed(each), number=None, question=None) for each in older),
            *map(_typed, newest),
        ),
        newest,
        left_out=False,
        rules=rules,
        root=None if entry.repo is None else entry.repo.checkout,
    )


def _typed(record: SaidRecordView) -> TypedWords:
    return TypedWords(
        record.id,
        record.written_at,
        record.text,
        record.question,
        cut=record.text_cut,
    )


def _rules_then(entry: Entry) -> MainRules:
    """The rules at the main branch's commit of then, by the hook's own reader. What
    cannot be read, such as a commit that is gone, grants nothing."""
    repo = entry.repo
    if repo is None:
        return MainRules.none("this session was in no git repo")
    if repo.main_ref is None:
        return MainRules.none("the main branch of then is not known")
    try:
        directory = Path(entry.record.cwd).resolve().relative_to(repo.checkout)
    except ValueError:
        return MainRules.none("the session's directory was not in the repo")
    limited = LimitedRun(
        subprocess.run,
        time.monotonic,
        MAIN_RULES_SECONDS,
        "the time for the main branch's rules ran out",
    )
    branch = repo.main_ref
    for prefix in _BRANCHES:
        branch = branch.removeprefix(prefix)
    return rules_at(
        Path(repo.git_directory),
        repo.refs[repo.main_ref],
        PurePosixPath(directory.as_posix()),
        limited,
        branch=branch,
    )


def why_withheld(
    decision: str,
    check: CaseCheck,
    shown: CheckInput,
    standing: Mapping[int, StandingAnswer],
) -> str | None:
    """Which orders of ``decision`` nothing allows, and why; ``None`` when each has its
    grant, or there is none."""
    facts = Facts(
        decision=decision,
        standing={number: answer.text for number, answer in standing.items()},
        said={record.id: record.text for record in shown.records},
        said_cut=frozenset(each.id for each in shown.records if each.text_cut),
        stopped=check.stopped,
        words_left_out=check.words_left_out,
        mandate=shown.mandate,
    )
    missing = [each for each in confirm(check.orders, facts) if each.why is not None]
    return (
        "; ".join(
            f"{each.order.action} ({each.order.on}): {each.why}" for each in missing
        )
        or None
    )
